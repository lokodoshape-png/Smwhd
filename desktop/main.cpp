// SMWHD para Windows: menu, biblioteca de jogos e tela de jogo (SDL2 + Dear ImGui).
#include "bps.h"
#include "kit.h"
#include "emu.h"
#include "imgui.h"
#include "imgui_internal.h"
#include "imgui_impl_sdl2.h"
#include "imgui_impl_sdlrenderer2.h"
#include "miniz.h"
#include <SDL.h>
#include <SDL_syswm.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <map>
#include <memory>
#include <functional>
#ifdef _WIN32
#include <windows.h>
#include <commdlg.h>
#include <shellapi.h>
#endif
namespace fs = std::filesystem;
extern const unsigned char font_medium[], font_bold[], logo_rgba[], tuim_rom[];
extern const unsigned font_medium_size, font_bold_size, tuim_rom_size;

static const ImVec4 INK(.086f, .188f, .310f, 1), SOFT(.35f, .45f, .57f, 1), BLUE(.043f, .42f, .796f, 1), AQUA(.05f, .60f, .55f, 1), CORAL(.85f, .30f, .15f, 1), MIST(.90f, .95f, .99f, 1), WHITE(1, 1, 1, 1);
enum Tela { HOME, GAMES, SETTINGS, HELP, ABOUT, KIT, PLAY, PAUSE };
static const char* BTN[12] = {"B", "Y", "Select", "Start", "Cima", "Baixo", "Esquerda", "Direita", "A", "X", "L", "R"};

struct Config {
    int demo = 0, scale = 4, clean = 1, compare = 0, aspect = 0, full = 0, volume = 80;
    int keys[12] = {SDL_SCANCODE_Z, SDL_SCANCODE_A, SDL_SCANCODE_RSHIFT, SDL_SCANCODE_RETURN, SDL_SCANCODE_UP, SDL_SCANCODE_DOWN,
                    SDL_SCANCODE_LEFT, SDL_SCANCODE_RIGHT, SDL_SCANCODE_X, SDL_SCANCODE_S, SDL_SCANCODE_Q, SDL_SCANCODE_W};
    std::string last;
} cfg;
static fs::path base;
static SDL_Window* win; static SDL_Renderer* ren; static SDL_Texture *texHd, *texOrig, *texLogo;
static SDL_AudioDeviceID dev; static SDL_GameController* padDev;
static ImFont *fText, *fBig;
static Tela screen = HOME, backTo = HOME;
static bool quit = false, gameOpen = false, fast = false; static int remap = -1;
static std::string current, message, confirmText; static std::function<void()> confirmFn; static bool askMsg = false, askConfirm = false;
static std::vector<std::string> games;
static HdRenderer *hd, *orig; static float S = 1;

static fs::path up(const std::string& s) { return fs::u8path(s); }
static std::string u8(const fs::path& p) { return p.u8string(); }
static std::string romPath(const std::string& id) { return u8(base / "jogos" / up(id + ".sfc")); }
static std::string savePath(const std::string& id, const std::string& ext) { return u8(base / "saves" / up(id + ext)); }
static bool exists(const std::string& p) { std::error_code e; return fs::exists(up(p), e); }
static void say(const std::string& s) { message = s; askMsg = true; }
static void ask(const std::string& s, std::function<void()> f) { confirmText = s; confirmFn = f; askConfirm = true; }

static void saveCfg() {
    std::ofstream o(base / "config.ini");
    o << "demo " << cfg.demo << "\nscale " << cfg.scale << "\nclean " << cfg.clean << "\ncompare " << cfg.compare << "\naspect " << cfg.aspect << "\nfull " << cfg.full << "\nvolume " << cfg.volume << "\nkeys";
    for (int k : cfg.keys) o << ' ' << k;
    o << "\nlast " << cfg.last << "\n";
}
static void loadCfg() {
    std::ifstream i(base / "config.ini"); std::string k;
    while (i >> k) {
        if (k == "demo") i >> cfg.demo; else if (k == "scale") i >> cfg.scale; else if (k == "clean") i >> cfg.clean; else if (k == "compare") i >> cfg.compare;
        else if (k == "aspect") i >> cfg.aspect; else if (k == "full") i >> cfg.full; else if (k == "volume") i >> cfg.volume;
        else if (k == "keys") { for (int& x : cfg.keys) { i >> x; if (x <= 0 || x >= SDL_NUM_SCANCODES) x = SDL_SCANCODE_UNKNOWN; } }
        else if (k == "last") { i.ignore(1); std::getline(i, cfg.last); }
    }
    if (cfg.scale != 1 && cfg.scale != 6) cfg.scale = 4;
    cfg.volume = std::max(0, std::min(100, cfg.volume));
}
static void refresh() {
    games.clear(); std::error_code e; std::vector<std::pair<fs::file_time_type, std::string>> v;
    for (auto& f : fs::directory_iterator(base / "jogos", e)) if (f.path().extension() == ".sfc") v.push_back({fs::last_write_time(f.path(), e), u8(f.path().stem())});
    std::sort(v.rbegin(), v.rend());
    for (auto& g : v) games.push_back(g.second);
}
static bool isRom(std::string n) {
    size_t d = n.rfind('.'); if (d == std::string::npos) return false;
    n = n.substr(d); for (char& c : n) c = (char)tolower((unsigned char)c);
    return n == ".sfc" || n == ".smc" || n == ".fig" || n == ".swc";
}
static void addGame(const std::string& p) {
    std::error_code e; auto sz = fs::file_size(up(p), e);
    if (e || sz > (16u << 20)) { say("Não consegui abrir esse arquivo, ou ele é grande demais para um jogo de SNES."); return; }
    std::ifstream f(up(p), std::ios::binary); std::vector<char> d((std::istreambuf_iterator<char>(f)), {});
    std::string name = u8(up(p).filename());
    if (d.size() > 4 && !memcmp(d.data(), "PK\3\4", 4)) {
        mz_zip_archive z; memset(&z, 0, sizeof z); bool ok = false;
        if (mz_zip_reader_init_mem(&z, d.data(), d.size(), 0)) {
            for (unsigned i = 0; i < mz_zip_reader_get_num_files(&z) && !ok; i++) {
                mz_zip_archive_file_stat st;
                if (!mz_zip_reader_file_stat(&z, i, &st) || st.m_is_directory || !isRom(st.m_filename) || st.m_uncomp_size > (16u << 20)) continue;
                std::vector<char> r((size_t)st.m_uncomp_size);
                if (mz_zip_reader_extract_to_mem(&z, i, r.data(), r.size(), 0)) { d.swap(r); ok = true; std::string n = st.m_filename; size_t s = n.find_last_of("/\\"); name = s == std::string::npos ? n : n.substr(s + 1); }
            }
            mz_zip_reader_end(&z);
        }
        if (!ok) { say("Esse ZIP não tem um jogo de SNES (.sfc ou .smc) dentro."); return; }
    }
    if (!isRom(name) || d.size() < 0x8000) { say("Escolha um jogo de SNES: arquivo .sfc, .smc ou .zip."); return; }
    std::string id = name.substr(0, name.rfind('.'));
    for (char& c : id) if (strchr("<>:\"/\\|?*", c) || (unsigned char)c < 32) c = '_';
    std::ofstream o(up(romPath(id)), std::ios::binary); o.write(d.data(), d.size()); o.close();
    if (!o) { say("Não consegui guardar o jogo."); return; }
    refresh(); screen = GAMES;
}
#ifdef _WIN32
static std::string dialog(bool save, const wchar_t* filter, const std::wstring& name) {
    wchar_t buf[2048] = L""; wcsncpy(buf, name.c_str(), 2000);
    OPENFILENAMEW o; memset(&o, 0, sizeof o); o.lStructSize = sizeof o;
    SDL_SysWMinfo wi; SDL_VERSION(&wi.version); if (SDL_GetWindowWMInfo(win, &wi)) o.hwndOwner = wi.info.win.window;
    o.lpstrFilter = filter; o.lpstrFile = buf; o.nMaxFile = 2048;
    o.Flags = OFN_NOCHANGEDIR | (save ? OFN_OVERWRITEPROMPT : OFN_FILEMUSTEXIST);
    BOOL ok = save ? GetSaveFileNameW(&o) : GetOpenFileNameW(&o);
    return ok ? fs::path(buf).u8string() : "";
}
#else
static std::string dialog(bool, const wchar_t*, const std::wstring&) { say("Arraste o arquivo para a janela."); return ""; }
#endif
static void pickGame() { auto p = dialog(false, L"Jogos de SNES\0*.sfc;*.smc;*.zip;*.fig;*.swc\0", L""); if (!p.empty()) addGame(p); }

static void patchGame(const std::string& id, const std::string& p) {
    std::string name = id + " - " + u8(up(p).stem()), err = bpsApplyFile(romPath(id), p, romPath(name));
    if (err.empty()) { refresh(); say("Patch aplicado. O jogo modificado está na lista como:\n\n" + name + "\n\nO original continua lá."); } else say(err);
}
static void openFolder(const std::string& p) {
#ifdef _WIN32
    ShellExecuteW(nullptr, L"open", up(p).wstring().c_str(), nullptr, nullptr, SW_SHOWNORMAL);
#else
    (void)p;
#endif
}
static std::string kitGame, kitFolder;                      // jogo escolhido e a pasta dos PNGs dele
static std::string safeOut(const std::string& id) { std::error_code e; fs::create_directories(base / "patches", e); return u8(base / "patches" / up(id + " - minha edição.bps")); }
static void doExtract() {
    std::string er = kitExtract(romPath(kitGame), kitFolder);
    if (er.empty()) { openFolder(kitFolder); say("Gráficos extraídos para a pasta que acabou de abrir.\n\nEdite os PNGs mantendo o tamanho e o modo indexado, e depois clique em \"Gerar patch e jogo\"."); } else say(er);
}
static void doBuild() {
    std::string rep, name = kitGame + " - minha edição", out = safeOut(kitGame), er = kitBuild(romPath(kitGame), kitFolder, out, romPath(name), rep);
    if (!er.empty()) { say(er); return; }
    refresh(); say("Pronto!" + (rep.empty() ? std::string() : "\n\nAlterados: " + rep) + "\n\nO jogo editado está em \"Meus jogos\" como \"" + name + "\", e o patch .bps foi salvo na pasta de patches.");
}
static void onAudio(const int16_t* d, size_t n) {
    if (!dev || fast || SDL_GetQueuedAudioSize(dev) > 32040 * 4 / 7) return;   // no maximo ~140 ms na fila
    static std::vector<int16_t> b; b.assign(d, d + n * 2);
    for (auto& s : b) s = (int16_t)(s * cfg.volume / 100);
    SDL_QueueAudio(dev, b.data(), (Uint32)(n * 4));
}
static void closeGame() {
    if (!gameOpen) return;
    emu::saveSram(savePath(current, ".srm")); emu::saveState(savePath(current, ".auto.state"));
    emu::unload(); gameOpen = false; if (dev) SDL_ClearQueuedAudio(dev);
}
static void play(const std::string& id, bool resume) {
    closeGame();
    if (!emu::load(romPath(id), u8(base / "saves"))) { say("Não deu para abrir. Esse arquivo não parece ser um jogo de SNES válido."); return; }
    current = cfg.last = id; gameOpen = true; fast = false; saveCfg();
    emu::loadSram(savePath(id, ".srm"));
    if (resume) emu::loadState(savePath(id, ".auto.state"));
    std::error_code e; fs::last_write_time(up(romPath(id)), fs::file_time_type::clock::now(), e); refresh();
    screen = PLAY;
}
static void pauseGame() { if (screen == PLAY) { screen = PAUSE; if (dev) SDL_ClearQueuedAudio(dev); emu::saveSram(savePath(current, ".srm")); } }

// ---------- pecas visuais ----------
static bool button(const char* t, ImVec4 c, ImVec2 sz, bool dark = false) {
    auto mix = [&](float k) { return ImVec4(c.x * k, c.y * k, c.z * k, 1); };
    ImGui::PushStyleColor(ImGuiCol_Button, c); ImGui::PushStyleColor(ImGuiCol_ButtonHovered, mix(.93f)); ImGui::PushStyleColor(ImGuiCol_ButtonActive, mix(.85f));
    ImGui::PushStyleColor(ImGuiCol_Text, dark ? BLUE : WHITE);
    bool r = ImGui::Button(t, sz); ImGui::PopStyleColor(4); return r;
}
static void text(const char* t, ImVec4 c, bool wrap = true) { ImGui::PushStyleColor(ImGuiCol_Text, c); if (wrap) ImGui::TextWrapped("%s", t); else ImGui::TextUnformatted(t); ImGui::PopStyleColor(); }
static void heading(const char* t) { ImGui::Dummy({0, 6 * S}); text(t, INK); }
static bool choice(const char* id, std::initializer_list<const char*> names, int& sel) {
    ImGui::PushID(id); int i = 0, n = (int)names.size(); bool ch = false;
    float w = (ImGui::GetContentRegionAvail().x - (n - 1) * 8 * S) / n;
    for (auto s : names) { if (i) ImGui::SameLine(0, 8 * S); if (button(s, i == sel ? BLUE : MIST, {w, 42 * S}, i != sel)) { sel = i; ch = true; } i++; }
    ImGui::PopID(); return ch;
}
static void sky(ImDrawList* d, float w, float h) {
    d->AddRectFilledMultiColor({0, 0}, {w, h}, IM_COL32(31, 134, 232, 255), IM_COL32(70, 170, 240, 255), IM_COL32(170, 232, 226, 255), IM_COL32(96, 200, 235, 255));
    static const float o[][4] = {{.08f, .16f, 60, .5f}, {.90f, .18f, 90, .35f}, {.20f, .86f, 80, .6f}, {.95f, .78f, 60, .7f}, {.70f, .95f, 70, .45f}, {.42f, .06f, 40, .8f}};
    float t = SDL_GetTicks() / 1000.f;
    for (int i = 0; i < 6; i++) {
        float x = o[i][0] * w, y = o[i][1] * h + sinf(t * o[i][3] + i) * 14 * S, r = o[i][2] * S, s = r / 5; ImU32 c = IM_COL32(255, 255, 255, 46);
        d->PathArcTo({x, y}, r, -IM_PI / 2, IM_PI / 2, 40); d->PathFillConvex(c);
        for (int k = -5; k < 5; k++) { float n = roundf(sqrtf(25 - (k + .5f) * (k + .5f))); d->AddRectFilled({x - n * s, y + k * s}, {x, y + (k + 1) * s}, c); }
    }
}
static bool card(const char* id, float w, float h, const char* title) {
    ImVec2 v = ImGui::GetIO().DisplaySize;
    ImGui::SetNextWindowPos({v.x / 2, v.y / 2}, ImGuiCond_Always, {.5f, .5f}); ImGui::SetNextWindowSize({std::min(w * S, v.x - 20), std::min(h * S, v.y - 20)});
    ImGui::Begin(id, nullptr, ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings);
    if (ImGui::IsWindowAppearing()) ImGui::SetWindowFocus();
    bool back = false;
    if (title) {
        ImGui::PushFont(fBig); ImGui::SetWindowFontScale(.72f); text(title, INK, false); ImGui::SetWindowFontScale(1); ImGui::PopFont();
        ImGui::SameLine(ImGui::GetWindowWidth() - 134 * S); back = button("Voltar", MIST, {110 * S, 42 * S}, true);
        ImGui::BeginChild("corpo", {0, 0}, ImGuiChildFlags_NavFlattened);
    }
    return back || (title && !ImGui::IsPopupOpen(nullptr, ImGuiPopupFlags_AnyPopup) && remap < 0 && (ImGui::IsKeyPressed(ImGuiKey_Escape, false) || ImGui::IsKeyPressed(ImGuiKey_GamepadFaceRight, false)));
}
static void home() {
    card("inicio", 420, 664, nullptr);
    float w = ImGui::GetContentRegionAvail().x; ImVec2 b{w, 50 * S};
    ImGui::SetCursorPosX((ImGui::GetWindowWidth() - 120 * S) / 2); ImGui::Image((ImTextureID)(intptr_t)texLogo, {120 * S, 120 * S});
    ImGui::PushFont(fBig); float tw = ImGui::CalcTextSize("SMWHD").x; ImGui::SetCursorPosX((ImGui::GetWindowWidth() - tw) / 2); text("SMWHD", INK, false); ImGui::PopFont();
    const char* sub = "Seus jogos de SNES em alta definição"; ImGui::SetCursorPosX((ImGui::GetWindowWidth() - ImGui::CalcTextSize(sub).x) / 2); text(sub, SOFT, false);
    ImGui::Dummy({0, 6 * S});
    if (!cfg.last.empty() && exists(romPath(cfg.last))) { if (button("Continuar", CORAL, b)) play(cfg.last, true); ImGui::SetItemDefaultFocus(); }
    else { if (button("Adicionar jogo", CORAL, b)) pickGame(); ImGui::SetItemDefaultFocus(); }
    if (button("Meus jogos", BLUE, b)) { refresh(); screen = GAMES; }
    if (button("Criar patch", BLUE, b)) { refresh(); screen = KIT; }
    if (button("Configurações", BLUE, b)) { backTo = HOME; screen = SETTINGS; }
    if (button("Como jogar", MIST, b, true)) { backTo = HOME; screen = HELP; }
    if (button("Sobre", MIST, b, true)) screen = ABOUT;
    if (button("Sair", MIST, b, true)) quit = true;
    ImGui::End();
}
static void gamesScreen() {
    if (card("jogos", 760, 600, "Meus jogos")) screen = HOME;
    if (button("Adicionar jogo", CORAL, {ImGui::GetContentRegionAvail().x, 48 * S})) pickGame();
    text(games.empty() ? "Escolha o arquivo do seu jogo (.sfc, .smc ou .zip), ou arraste ele para esta janela. Fica guardado só neste computador." : "Você também pode arrastar um jogo para esta janela.", SOFT);
    auto copy = games; bool del = false; std::string delId;
    for (auto& g : copy) {
        ImGui::PushID(g.c_str()); ImGui::Separator(); text(g.c_str(), INK);
        bool res = exists(savePath(g, ".auto.state"));
        if (button(res ? "Continuar" : "Jogar", BLUE, {170 * S, 42 * S})) play(g, res);
        if (res) { ImGui::SameLine(); if (button("Do início", MIST, {150 * S, 42 * S}, true)) play(g, false); }
        ImGui::SameLine(); if (button("Aplicar patch", MIST, {170 * S, 42 * S}, true)) { auto p = dialog(false, L"Patch BPS\0*.bps\0", L""); if (!p.empty()) patchGame(g, p); }
        ImGui::SameLine(); if (button("Excluir", MIST, {120 * S, 42 * S}, true)) { del = true; delId = g; }
        ImGui::PopID();
    }
    if (del) ask("Excluir \"" + delId + "\"?\n\nO jogo e o progresso salvo aqui serão apagados. O seu arquivo original não é afetado.", [delId] {
        std::error_code e; fs::remove(up(romPath(delId)), e);
        for (auto x : {".srm", ".auto.state", ".1.state", ".2.state", ".3.state"}) fs::remove(up(savePath(delId, x)), e);
        refresh(); });
    ImGui::EndChild(); ImGui::End();
}
static void kitScreen() {
    if (card("kit", 760, 640, "Criar patch")) screen = HOME;
    if (std::find(games.begin(), games.end(), kitGame) == games.end()) kitGame = games.empty() ? "" : games[0];
    const float W = ImGui::GetContentRegionAvail().x;
    if (games.empty()) { text("Adicione um jogo primeiro.", SOFT); if (button("Adicionar jogo", CORAL, {W, 48 * S})) pickGame(); ImGui::EndChild(); ImGui::End(); return; }
    kitFolder = u8(base / "edicao" / up(kitGame));
    heading("1. Escolha o jogo"); ImGui::SetNextItemWidth(W);
    if (ImGui::BeginCombo("##jogo", kitGame.c_str())) { for (auto& g : games) if (ImGui::Selectable(g.c_str(), g == kitGame)) kitGame = g; ImGui::EndCombo(); }
    const bool has = exists(kitFolder + "/GFX00.png"); const float h = (W - 8 * S) / 2;
    heading("2. Extraia e edite os gráficos"); text("Cada arquivo vira um PNG. Edite no programa que preferir, sem mudar o tamanho nem o modo indexado.", SOFT);
    if (button(has ? "Extrair de novo" : "Extrair gráficos", BLUE, {h, 46 * S})) { if (has) ask("Extrair de novo?\n\nIsso apaga as edições que estão na pasta deste jogo.", doExtract); else doExtract(); }
    ImGui::SameLine(0, 8 * S); ImGui::BeginDisabled(!has); if (button("Abrir pasta", MIST, {h, 46 * S}, true)) openFolder(kitFolder); ImGui::EndDisabled();
    heading("3. Gere o resultado"); text("O programa remonta tudo, cria o patch .bps e já coloca o jogo editado na sua lista. O original não muda.", SOFT);
    ImGui::BeginDisabled(!has); if (button("Gerar patch e jogo", CORAL, {W, 50 * S})) doBuild(); ImGui::EndDisabled();
    if (button("Abrir pasta de patches", MIST, {W, 44 * S}, true)) { safeOut(kitGame); openFolder(u8(base / "patches")); }
    heading("Já tem um jogo modificado?"); text("Escolha o arquivo modificado e o programa cria o .bps com as diferenças para o jogo selecionado acima.", SOFT);
    if (button("Criar patch comparando", MIST, {W, 44 * S}, true)) {
        auto m = dialog(false, L"Jogo modificado\0*.sfc;*.smc\0", L"");
        if (!m.empty()) { std::string out = u8(up(safeOut(kitGame)).parent_path() / up(u8(up(m).stem()) + ".bps")), er = kitCreateBps(romPath(kitGame), m, out); if (er.empty()) { openFolder(u8(base / "patches")); say("Patch criado na pasta de patches."); } else say(er); }
    }
    ImGui::EndChild(); ImGui::End();
}
static void settings() {
    if (card("config", 760, 640, "Configurações")) { remap = -1; saveCfg(); screen = backTo; }
    heading("Qualidade da imagem"); int q = cfg.scale == 6 ? 1 : cfg.scale == 1 ? 2 : 0;
    if (choice("q", {"HD 4x", "Ultra HD 6x", "Original"}, q)) cfg.scale = q == 1 ? 6 : q == 2 ? 1 : 4;
    heading("Acabamento"); int c = !cfg.clean; if (choice("c", {"Limpo", "Com pontilhado"}, c)) cfg.clean = !c;
    heading("Exibição"); choice("m", {"Normal", "Comparar original e HD"}, cfg.compare);
    choice("a", {"Proporção da TV", "Pixels quadrados"}, cfg.aspect);
    if (choice("f", {"Em janela", "Tela cheia"}, cfg.full)) SDL_SetWindowFullscreen(win, cfg.full ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0);
    heading("Volume"); ImGui::SetNextItemWidth(ImGui::GetContentRegionAvail().x); ImGui::SliderInt("##vol", &cfg.volume, 0, 100, "%d%%");
    heading("Teclado"); text("Clique em um botão e aperte a tecla que quer usar.", SOFT);
    float w = (ImGui::GetContentRegionAvail().x - 24 * S) / 4;
    static const int order[12] = {4, 5, 6, 7, 0, 8, 1, 9, 10, 11, 3, 2};
    for (int i = 0; i < 12; i++) {
        int k = order[i]; if (i % 4) ImGui::SameLine(0, 8 * S); ImGui::PushID(k);
        std::string t = std::string(BTN[k]) + "\n" + (remap == k ? "aperte..." : SDL_GetScancodeName((SDL_Scancode)cfg.keys[k]));
        if (button(t.c_str(), remap == k ? AQUA : MIST, {w, 62 * S}, remap != k)) remap = k; ImGui::PopID();
    }
    if (button("Voltar ao teclado padrão", MIST, {ImGui::GetContentRegionAvail().x, 42 * S}, true)) memcpy(cfg.keys, Config().keys, sizeof cfg.keys);
    ImGui::EndChild(); ImGui::End();
}
static void help() {
    if (card("ajuda", 720, 560, "Como jogar")) screen = backTo;
    auto row = [](const char* a, std::string b) { text(a, INK, false); ImGui::SameLine(260 * S); text(b.c_str(), SOFT); };
    heading("No teclado");
    for (int k : {4, 5, 6, 7, 0, 8, 1, 9, 10, 11, 3, 2}) row(BTN[k], SDL_GetScancodeName((SDL_Scancode)cfg.keys[k]));
    heading("Atalhos"); row("Abrir o menu", "Esc"); row("Salvar rápido", "F5"); row("Carregar rápido", "F8"); row("Acelerar", "segure Tab"); row("Tela cheia", "F11");
    heading("Com controle"); text("É só conectar. Os botões seguem a posição do controle de SNES, e o botão central (ou apertar o analógico esquerdo) abre o menu.", SOFT);
    heading("Patches"); text("Em \"Meus jogos\", use \"Aplicar patch\" e escolha um arquivo .bps. O programa cria uma cópia modificada e mantém o jogo original.", SOFT);
    heading("Seu progresso"); text("O jogo salva sozinho ao sair. \"Continuar\" volta exatamente de onde você parou.", SOFT);
    ImGui::EndChild(); ImGui::End();
}
static void about() {
    if (card("sobre", 680, 480, "Sobre")) screen = HOME;
    text("SMWHD 1.1", INK);
    text("Roda jogos de SNES e amplia a imagem em tempo real, com cenário e personagens tratados separadamente. O jogo não é modificado.", SOFT);
    heading("Nenhum jogo incluído"); text("Use o arquivo do jogo que você possui.", SOFT);
    heading("Créditos"); text("Baseado no Snes9x (uso não comercial). Ampliação xBRZ, de Zenju (GPLv3). Dear ImGui, SDL2, miniz, LodePNG e fonte Poppins. Este app não é ligado à Nintendo.", SOFT);
    ImGui::EndChild(); ImGui::End();
}
static void pauseMenu() {
    if (card("pausa", 640, 660, "Jogo pausado")) screen = PLAY;
    float W = ImGui::GetContentRegionAvail().x;
    if (button("Continuar", BLUE, {W, 48 * S})) screen = PLAY; ImGui::SetItemDefaultFocus();
    heading("Salvar e carregar");
    for (int i = 1; i <= 3; i++) {
        ImGui::PushID(i); std::string p = savePath(current, "." + std::to_string(i) + ".state"); bool has = exists(p);
        std::string t = "Espaço " + std::to_string(i) + (has ? "" : " (vazio)");
        ImGui::AlignTextToFramePadding(); text(t.c_str(), has ? INK : SOFT, false); ImGui::SameLine(W - 290 * S);
        if (button("Salvar", AQUA, {140 * S, 42 * S})) say(emu::saveState(p) ? "Jogo salvo." : "Não consegui salvar."); ImGui::SameLine();
        ImGui::BeginDisabled(!has); if (button("Carregar", MIST, {140 * S, 42 * S}, true)) { if (emu::loadState(p)) screen = PLAY; else say("Não consegui carregar."); } ImGui::EndDisabled();
        ImGui::PopID();
    }
    heading("Progresso do cartucho"); float h = (W - 8 * S) / 2;
    if (button("Importar .srm", MIST, {h, 42 * S}, true)) {
        auto p = dialog(false, L"Progresso (.srm)\0*.srm\0", L"");
        if (!p.empty()) { if (emu::loadSram(p)) { emu::reset(); emu::forceSram(savePath(current, ".srm")); say("Progresso importado."); } else say("Não consegui importar."); }
    }
    ImGui::SameLine(0, 8 * S);
    if (button("Exportar .srm", MIST, {h, 42 * S}, true)) {
        auto p = dialog(true, L"Progresso (.srm)\0*.srm\0", L"progresso.srm");
        if (!p.empty()) { emu::forceSram(savePath(current, ".srm")); std::error_code e; fs::copy_file(up(savePath(current, ".srm")), up(p), fs::copy_options::overwrite_existing, e); say(e ? "Não consegui exportar." : "Progresso exportado."); }
    }
    ImGui::Dummy({0, 8 * S});
    if (button("Configurações", MIST, {W, 44 * S}, true)) { backTo = PAUSE; screen = SETTINGS; }
    if (button("Como jogar", MIST, {W, 44 * S}, true)) { backTo = PAUSE; screen = HELP; }
    if (button("Reiniciar o jogo", MIST, {W, 44 * S}, true)) ask("Reiniciar o jogo?\n\nO que você não salvou será perdido.", [] { emu::reset(); screen = PLAY; });
    if (button("Menu inicial", CORAL, {W, 44 * S})) { closeGame(); screen = HOME; }
    ImGui::EndChild(); ImGui::End();
}
static void popups() {
    ImVec2 c = ImGui::GetMainViewport()->GetCenter();
    if (askMsg) { ImGui::OpenPopup("aviso"); askMsg = false; } if (askConfirm) { ImGui::OpenPopup("confirma"); askConfirm = false; }
    const auto fl = ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_AlwaysAutoResize | ImGuiWindowFlags_NoMove;
    ImGui::SetNextWindowPos(c, ImGuiCond_Always, {.5f, .5f});
    if (ImGui::BeginPopupModal("aviso", nullptr, fl)) {
        ImGui::PushTextWrapPos(400 * S); text(message.c_str(), INK, false); ImGui::PopTextWrapPos(); ImGui::Dummy({400 * S, 4 * S});
        if (button("Entendi", BLUE, {400 * S, 44 * S})) ImGui::CloseCurrentPopup(); ImGui::SetItemDefaultFocus(); ImGui::EndPopup();
    }
    ImGui::SetNextWindowPos(c, ImGuiCond_Always, {.5f, .5f});
    if (ImGui::BeginPopupModal("confirma", nullptr, fl)) {
        ImGui::PushTextWrapPos(420 * S); ImGui::PushStyleColor(ImGuiCol_Text, INK); ImGui::TextWrapped("%s", confirmText.c_str()); ImGui::PopStyleColor(); ImGui::PopTextWrapPos(); ImGui::Dummy({420 * S, 4 * S});
        if (button("Cancelar", MIST, {206 * S, 44 * S}, true)) ImGui::CloseCurrentPopup(); ImGui::SetItemDefaultFocus(); ImGui::SameLine(0, 8 * S);
        if (button("Confirmar", CORAL, {206 * S, 44 * S})) { ImGui::CloseCurrentPopup(); confirmFn(); } ImGui::EndPopup();
    }
}
// ---------- jogo ----------
static uint16_t readPad() {
    const Uint8* k = SDL_GetKeyboardState(nullptr); uint16_t m = 0;
    for (int i = 0; i < 12; i++) if (k[cfg.keys[i]]) m |= 1 << i;
    if (padDev) {
        static const int b[12] = {SDL_CONTROLLER_BUTTON_A, SDL_CONTROLLER_BUTTON_X, SDL_CONTROLLER_BUTTON_BACK, SDL_CONTROLLER_BUTTON_START, SDL_CONTROLLER_BUTTON_DPAD_UP, SDL_CONTROLLER_BUTTON_DPAD_DOWN,
            SDL_CONTROLLER_BUTTON_DPAD_LEFT, SDL_CONTROLLER_BUTTON_DPAD_RIGHT, SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_Y, SDL_CONTROLLER_BUTTON_LEFTSHOULDER, SDL_CONTROLLER_BUTTON_RIGHTSHOULDER};
        for (int i = 0; i < 12; i++) if (SDL_GameControllerGetButton(padDev, (SDL_GameControllerButton)b[i])) m |= 1 << i;
        int x = SDL_GameControllerGetAxis(padDev, SDL_CONTROLLER_AXIS_LEFTX), y = SDL_GameControllerGetAxis(padDev, SDL_CONTROLLER_AXIS_LEFTY);
        if (y < -15000) m |= 16; if (y > 15000) m |= 32; if (x < -15000) m |= 64; if (x > 15000) m |= 128;
    }
    if ((m & 48) == 48) m &= ~48; if ((m & 192) == 192) m &= ~192;
    return m;
}
static void upload(SDL_Texture*& t, const HdRenderer& r) {
    int w = 0, h = 0; if (t) SDL_QueryTexture(t, 0, 0, &w, &h);
    if (w != r.width() || h != r.height()) {
        if (t) SDL_DestroyTexture(t);
        t = SDL_CreateTexture(ren, SDL_PIXELFORMAT_ABGR8888, SDL_TEXTUREACCESS_STREAMING, r.width(), r.height()); SDL_SetTextureBlendMode(t, SDL_BLENDMODE_NONE);
        SDL_SetTextureScaleMode(t, &r == orig ? SDL_ScaleModeNearest : SDL_ScaleModeLinear);
    }
    SDL_UpdateTexture(t, 0, r.pixels(), r.width() * 4);
}
static void drawGame(bool fresh) {
    const RawFrame& f = emu::frame(); if (!f.width) return;
    bool useHd = cfg.scale > 1, cmp = cfg.compare && useHd;
    static int ls = 0, lc = 0, lm = 0; if (ls != cfg.scale || lc != cfg.clean || lm != cfg.compare) { ls = cfg.scale; lc = cfg.clean; lm = cfg.compare; fresh = true; }
    if (fresh || !(useHd ? texHd : texOrig)) {
        if (useHd) { hd->render(f, cfg.scale, cfg.clean); upload(texHd, *hd); }
        if (!useHd || cmp) { orig->render(f, 1); upload(texOrig, *orig); }
    }
    int W, H; SDL_GetRendererOutputSize(ren, &W, &H); int lines = f.height > 239 ? f.height / 2 : f.height;
    float ar = cfg.aspect ? 256.f / lines : 4.f / 3 * 224 / lines, w = (float)W, h = w / ar; if (h > H) { h = (float)H; w = h * ar; }
    SDL_FRect d{(W - w) / 2, (H - h) / 2, w, h}; SDL_RenderCopyF(ren, useHd ? texHd : texOrig, 0, &d);
    if (cmp) { SDL_Rect c{0, 0, W / 2, H}; SDL_RenderSetClipRect(ren, &c); SDL_RenderCopyF(ren, texOrig, 0, &d); SDL_RenderSetClipRect(ren, 0); SDL_SetRenderDrawColor(ren, 255, 255, 255, 255); SDL_Rect l{W / 2 - 1, (int)d.y, 3, (int)h}; SDL_RenderFillRect(ren, &l); }
}
static void style() {
    ImGuiStyle s; s.WindowRounding = 22; s.FrameRounding = 12; s.PopupRounding = 18; s.GrabRounding = 10; s.ScrollbarRounding = 8; s.WindowBorderSize = s.PopupBorderSize = 0;
    s.WindowPadding = {24, 22}; s.FramePadding = {12, 9}; s.ItemSpacing = {8, 9}; s.GrabMinSize = 22; s.ScrollbarSize = 12;
    s.Colors[ImGuiCol_WindowBg] = s.Colors[ImGuiCol_PopupBg] = ImVec4(1, 1, 1, .98f); s.Colors[ImGuiCol_FrameBg] = s.Colors[ImGuiCol_FrameBgHovered] = s.Colors[ImGuiCol_FrameBgActive] = MIST;
    s.Colors[ImGuiCol_Button] = s.Colors[ImGuiCol_ButtonHovered] = s.Colors[ImGuiCol_ButtonActive] = BLUE; s.Colors[ImGuiCol_Header] = s.Colors[ImGuiCol_HeaderHovered] = s.Colors[ImGuiCol_HeaderActive] = ImVec4(.80f, .89f, .98f, 1); s.Colors[ImGuiCol_SliderGrab] = s.Colors[ImGuiCol_SliderGrabActive] = BLUE; s.Colors[ImGuiCol_Text] = INK; s.Colors[ImGuiCol_Separator] = MIST; s.Colors[ImGuiCol_NavHighlight] = CORAL;
    s.Colors[ImGuiCol_ScrollbarBg] = ImVec4(0, 0, 0, 0); s.Colors[ImGuiCol_ScrollbarGrab] = ImVec4(.75f, .84f, .92f, 1); s.Colors[ImGuiCol_ModalWindowDimBg] = ImVec4(.086f, .188f, .31f, .5f);
    s.ScaleAllSizes(S); ImGui::GetStyle() = s; ImGui::GetIO().FontGlobalScale = S / 2;
}
int main(int argc, char** argv) {
    // Opcoes de teste: --rom arquivo --tela nome --foto arquivo.bmp --quadros n
    std::string rom, shot, scr, bpsTest; int frames = 0;
    for (int i = 1; i < argc; i++) { std::string a = argv[i]; if (a[0] != '-') rom = a; else if (i + 1 < argc) { std::string v = argv[++i]; if (a == "--rom") rom = v; else if (a == "--bps") bpsTest = v; else if (a == "--foto") shot = v; else if (a == "--tela") scr = v; else if (a == "--quadros") frames = atoi(v.c_str()); } }
#ifdef _WIN32
    SetProcessDPIAware();
#endif
    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER) != 0) { SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "SMWHD", SDL_GetError(), nullptr); return 1; }
    char* p = SDL_GetPrefPath("", "SMWHD"); base = up(p ? p : "."); SDL_free(p); std::error_code e; fs::create_directories(base / "jogos", e); fs::create_directories(base / "saves", e);
    loadCfg();
    if (!cfg.demo) { std::ofstream o(up(romPath("Tuim - demonstração")), std::ios::binary); o.write((const char*)tuim_rom, tuim_rom_size); cfg.demo = 1; o.close(); saveCfg(); }
    refresh();
    SDL_SetHint(SDL_HINT_RENDER_SCALE_QUALITY, "1");
    SDL_Rect ub{0, 0, 1280, 720}; SDL_GetDisplayUsableBounds(0, &ub); int wh = std::min(1080, ub.h * 4 / 5), ww = std::min(ub.w * 9 / 10, wh * 16 / 10);
    win = SDL_CreateWindow("SMWHD", SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, ww, wh, SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI | (cfg.full ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0));
    if (win) { SDL_SetWindowMinimumSize(win, 640, 480); ren = SDL_CreateRenderer(win, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC); if (!ren) ren = SDL_CreateRenderer(win, -1, SDL_RENDERER_SOFTWARE); }
    if (!ren) { SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "SMWHD", SDL_GetError(), nullptr); return 1; }
    if (SDL_InitSubSystem(SDL_INIT_AUDIO) == 0) { SDL_AudioSpec a{}; a.freq = 32040; a.format = AUDIO_S16SYS; a.channels = 2; a.samples = 512; dev = SDL_OpenAudioDevice(0, 0, &a, 0, 0); if (dev) SDL_PauseAudioDevice(dev, 0); }
    emu::onAudio = onAudio; HdRenderer h1, h2; hd = &h1; orig = &h2;
    texLogo = SDL_CreateTexture(ren, SDL_PIXELFORMAT_ABGR8888, SDL_TEXTUREACCESS_STATIC, 256, 256); SDL_UpdateTexture(texLogo, 0, logo_rgba, 1024); SDL_SetTextureBlendMode(texLogo, SDL_BLENDMODE_BLEND);
    ImGui::CreateContext(); auto& io = ImGui::GetIO(); io.IniFilename = nullptr; io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard | ImGuiConfigFlags_NavEnableGamepad;
    ImFontConfig fc; fc.FontDataOwnedByAtlas = false; fText = io.Fonts->AddFontFromMemoryTTF((void*)font_medium, font_medium_size, 36, &fc); fBig = io.Fonts->AddFontFromMemoryTTF((void*)font_bold, font_bold_size, 78, &fc);
    ImGui_ImplSDL2_InitForSDLRenderer(win, ren); ImGui_ImplSDLRenderer2_Init(ren);
    if (!rom.empty()) { addGame(rom); std::string id = u8(up(rom).stem()); if (exists(romPath(id))) play(id, false); }
    if (!bpsTest.empty() && gameOpen) { std::string id = current; closeGame(); patchGame(id, bpsTest); }
    if (scr == "jogos") screen = GAMES; if (scr == "kit") screen = KIT; if (scr == "config") screen = SETTINGS; if (scr == "ajuda") screen = HELP;
    double freq = (double)SDL_GetPerformanceFrequency(), last = SDL_GetPerformanceCounter() / freq, acc = 0; int count = 0, sram = 0; const double t0 = last;
    while (!quit) {
        SDL_Event ev;
        while (SDL_PollEvent(&ev)) {
            if (ev.type == SDL_QUIT) quit = true;
            if (ev.type == SDL_CONTROLLERDEVICEADDED && !padDev) padDev = SDL_GameControllerOpen(ev.cdevice.which);
            if (ev.type == SDL_CONTROLLERDEVICEREMOVED && padDev && ev.cdevice.which == SDL_JoystickInstanceID(SDL_GameControllerGetJoystick(padDev))) { SDL_GameControllerClose(padDev); padDev = nullptr; pauseGame(); }
            if (ev.type == SDL_DROPFILE) { std::string f = ev.drop.file; SDL_free(ev.drop.file); if (screen != PLAY && screen != PAUSE && !gameOpen) addGame(f); }
            if (ev.type == SDL_WINDOWEVENT && ev.window.event == SDL_WINDOWEVENT_FOCUS_LOST) pauseGame();
            if (ev.type == SDL_KEYDOWN && !ev.key.repeat) {
                auto sc = ev.key.keysym.scancode;
                if (remap >= 0) { if (sc != SDL_SCANCODE_ESCAPE) cfg.keys[remap] = sc; remap = -1; continue; }
                if (sc == SDL_SCANCODE_F11) { cfg.full = !cfg.full; SDL_SetWindowFullscreen(win, cfg.full ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0); saveCfg(); }
                if (screen == PLAY) {
                    if (sc == SDL_SCANCODE_ESCAPE) { pauseGame(); continue; }
                    if (sc == SDL_SCANCODE_F5) emu::saveState(savePath(current, ".1.state"));
                    if (sc == SDL_SCANCODE_F8 && exists(savePath(current, ".1.state"))) emu::loadState(savePath(current, ".1.state"));
                }
            }
            if (ev.type == SDL_CONTROLLERBUTTONDOWN && screen == PLAY && (ev.cbutton.button == SDL_CONTROLLER_BUTTON_GUIDE || ev.cbutton.button == SDL_CONTROLLER_BUTTON_LEFTSTICK)) { pauseGame(); continue; }
            if (screen != PLAY || ev.type == SDL_WINDOWEVENT) ImGui_ImplSDL2_ProcessEvent(&ev);
        }
        double now = SDL_GetPerformanceCounter() / freq, dt = now - last; last = now; bool fresh = false;
        if (screen == PLAY) {
            fast = SDL_GetKeyboardState(nullptr)[SDL_SCANCODE_TAB]; double step = 1 / emu::fps();
            // Ajuste de no maximo 0,5% para acompanhar o relogio da placa de som.
            if (dev && !fast) { double q = SDL_GetQueuedAudioSize(dev) / (32040.0 * 4); step *= 1 + std::max(-.005, std::min(.005, (q - .07) * .1)); }
            acc += std::min(dt, .1) * (fast ? 3 : 1);
            while (acc >= step) { acc -= step; emu::pad[0] = readPad(); emu::runFrame(); fresh = true; count++; if (++sram >= 120) { sram = 0; emu::saveSram(savePath(current, ".srm")); } }
        } else acc = 0;
        int W, H; SDL_GetRendererOutputSize(ren, &W, &H); float ns = std::max(.6f, std::min(H / 720.f, W / 800.f)); if (ns != S || io.FontGlobalScale == 1) { S = ns; style(); }
        SDL_SetRenderDrawColor(ren, 0, 0, 0, 255); SDL_RenderClear(ren); if (gameOpen) drawGame(fresh);
        ImGui_ImplSDLRenderer2_NewFrame(); ImGui_ImplSDL2_NewFrame(); ImGui::NewFrame();
        ImVec2 v = io.DisplaySize; auto* bg = ImGui::GetBackgroundDrawList();
        if (!gameOpen) sky(bg, v.x, v.y); else if (screen != PLAY) bg->AddRectFilled({0, 0}, v, IM_COL32(22, 48, 79, 140));
        SDL_ShowCursor(screen != PLAY);
        switch (screen) { case HOME: home(); break; case GAMES: gamesScreen(); break; case SETTINGS: settings(); break; case KIT: kitScreen(); break; case HELP: help(); break; case ABOUT: about(); break; case PAUSE: pauseMenu(); break; default: break; }
        popups(); ImGui::Render(); ImGui_ImplSDLRenderer2_RenderDrawData(ImGui::GetDrawData(), ren);
        static int n = 0;
        if (frames && ++n == frames / 2 && scr == "pausa") pauseGame();
        if (frames && n >= frames) {
            if (!shot.empty()) { SDL_Surface* s = SDL_CreateRGBSurfaceWithFormat(0, W, H, 32, SDL_PIXELFORMAT_ARGB8888); SDL_RenderReadPixels(ren, 0, SDL_PIXELFORMAT_ARGB8888, s->pixels, s->pitch); SDL_SaveBMP(s, shot.c_str()); }
            FILE* o = fopen((shot + ".txt").c_str(), "w"); if (o) { fprintf(o, "quadros emulados %d em %.1fs, desenhados %d, audio %s\n", count, now - t0, n, dev ? "ok" : "nao"); fclose(o); } quit = true;
        }
        SDL_RenderPresent(ren);
        if (screen == PLAY && !fresh) SDL_Delay(1);
        if (SDL_GetWindowFlags(win) & SDL_WINDOW_MINIMIZED) SDL_Delay(30);
    }
    closeGame(); saveCfg(); SDL_Quit(); return 0;
}
