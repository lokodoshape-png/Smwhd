#include "kit.h"
#include "bps.h"
#include "emu.h"
#include "lodepng/lodepng.h"
#include <algorithm>
#include <cctype>
#include <cstring>
#include <filesystem>
#include <unordered_map>
namespace fs = std::filesystem;
using Bytes = std::vector<uint8_t>;
struct Fail { std::string why; };
static const int LO = 0x3992, HI = 0x39C4, BANK = 0x39F6, COUNT = 0x32;     // $00:B992, $00:B9C4, $00:B9F6
static const int TOTAL = 0x34;                                             // 32 e 33 tem endereco fixo no codigo
static const int MODE7 = 0x27;

static std::string hex(unsigned v, int n) { char b[16]; snprintf(b, sizeof b, "%0*X", n, v); return b; }
static int bppOf(int i) { return (i >= 0x28 && i <= 0x2B) || i == 0x2F ? 2 : 3; }
static size_t pcOf(const Bytes& r, int i) {
    if (i == 0x32) return 0x43FC0;
    if (i == 0x33) return 0x40000;
    return (size_t)(r[BANK + i] & 0x7F) << 15 | ((r[HI + i] << 8 | r[LO + i]) & 0x7FFF);
}
static Bytes readRom(const std::string& p) {
    Bytes d; if (!emu::readFile(p, d)) throw Fail{"Não consegui abrir o jogo."};
    if (d.size() % 1024 == 512) d.erase(d.begin(), d.begin() + 512);
    if (d.size() < 0x8000) throw Fail{"Esse arquivo é pequeno demais para ser um jogo de SNES."};
    return d;
}
static Bytes unpack(const Bytes& d, size_t i, size_t& used) {
    const size_t s0 = i; Bytes o;
    auto get = [&]() -> uint8_t { if (i >= d.size()) throw Fail{"x"}; return d[i++]; };
    for (;;) {
        int h = get(); if (h == 0xFF) { used = i - s0; return o; }
        int c = h >> 5, n = (h & 31) + 1;
        if (c == 7) { c = h >> 2 & 7; n = ((h & 3) << 8 | get()) + 1; }
        if (o.size() + n > 0x10000) throw Fail{"x"};
        if (c == 0) while (n--) o.push_back(get());
        else if (c == 1) { uint8_t v = get(); o.insert(o.end(), n, v); }
        else if (c == 2) { uint8_t a = get(), b = get(); for (int k = 0; k < n; k++) o.push_back(k & 1 ? b : a); }
        else if (c == 3) { uint8_t v = get(); while (n--) o.push_back(v++); }
        else if (c == 4) { size_t p = get() << 8; p |= get(); if (p >= o.size()) throw Fail{"x"}; while (n--) { uint8_t v = o[p++]; o.push_back(v); } }
        else throw Fail{"x"};
    }
}
static Bytes pack(const Bytes& d) {
    const int n = (int)d.size(), MAX = 1024;
    std::unordered_map<uint32_t, std::vector<int>> seen; std::vector<std::pair<int, int>> far(n);
    for (int i = 0; i + 2 < n; i++) {
        auto& v = seen[d[i] | d[i + 1] << 8 | d[i + 2] << 16];
        for (int a = (int)v.size() - 1, t = 0; a >= 0 && t < 512; a--, t++) {
            int k = 3; while (k < MAX && i + k < n && d[v[a] + k] == d[i + k]) k++;
            if (k > far[i].first) far[i] = {k, v[a]};
        }
        v.push_back(i);
    }
    std::vector<int> r1(n + 1, 1), r2(n + 2, 2), r3(n + 1, 1), cost(n + 1, 0);
    for (int i = n - 2; i >= 0; i--) { if (d[i + 1] == d[i]) r1[i] = r1[i + 1] + 1; if (d[i + 1] == (uint8_t)(d[i] + 1)) r3[i] = r3[i + 1] + 1; }
    for (int i = n - 3; i >= 0; i--) if (d[i + 2] == d[i]) r2[i] = r2[i + 1] + 1;
    struct Step { int c, t, p; }; std::vector<Step> st(n);
    for (int i = n - 1; i >= 0; i--) {
        int best = 1 << 30; auto tryIt = [&](int c, int t, int arg, int p) { int v = cost[i + t] + arg + (t <= 32 ? 1 : 2); if (v < best) { best = v; st[i] = {c, t, p}; } };
        for (int t = 1; t <= std::min(MAX, n - i); t++) tryIt(0, t, t, 0);
        const int len[5] = {0, r1[i], i + 1 < n ? r2[i] : 0, r3[i], far[i].first};
        for (int c = 1; c < 5; c++) { int q = std::min({len[c], MAX, n - i}); for (int t = 2; t <= q; t++) tryIt(c, t, c == 2 || c == 4 ? 2 : 1, c == 4 ? far[i].second : 0); }
        cost[i] = best;
    }
    Bytes o;
    for (int i = 0; i < n;) {
        auto s = st[i]; if (s.t <= 32) o.push_back((uint8_t)(s.c << 5 | (s.t - 1))); else { o.push_back((uint8_t)(0xE0 | s.c << 2 | (s.t - 1) >> 8)); o.push_back((uint8_t)(s.t - 1)); }
        if (s.c == 4) { o.push_back((uint8_t)(s.p >> 8)); o.push_back((uint8_t)s.p); }
        else o.insert(o.end(), d.begin() + i, d.begin() + i + (s.c == 0 ? s.t : s.c == 2 ? 2 : 1));
        i += s.t;
    }
    o.push_back(0xFF); size_t u; if (unpack(o, 0, u) != d) throw Fail{"Falha interna ao comprimir os gráficos."};
    return o;
}
static uint8_t pixel(const Bytes& d, int bpp, size_t t, int x, int y) {
    size_t b = t * bpp * 8; int v = (d[b + y * 2] >> (7 - x) & 1) | (d[b + y * 2 + 1] >> (7 - x) & 1) << 1;
    return (uint8_t)(bpp == 3 ? v | (d[b + 16 + y] >> (7 - x) & 1) << 2 : v);
}
static void savePng(const std::string& p, const Bytes& d, int bpp) {
    const int n = (int)d.size() / (bpp * 8), h = (n + 15) / 16 * 8; Bytes px(128 * h), out;
    for (int t = 0; t < n; t++) for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) px[(t / 16 * 8 + y) * 128 + t % 16 * 8 + x] = pixel(d, bpp, t, x, y);
    lodepng::State s; s.encoder.auto_convert = 0;
    for (auto* m : {&s.info_raw, &s.info_png.color}) { m->colortype = LCT_PALETTE; m->bitdepth = 8; for (int i = 0; i < 1 << bpp; i++) { int g = i * 255 / ((1 << bpp) - 1); lodepng_palette_add(m, g, g, g, 255); } }
    if (lodepng::encode(out, px, 128, h, s) || !emu::writeFile(p, out.data(), out.size())) throw Fail{"Não consegui gravar os PNGs."};
}
static Bytes loadPng(const Bytes& file, const std::string& name, int bpp, size_t size) {
    lodepng::State s; s.decoder.color_convert = 0; Bytes raw; unsigned w = 0, h = 0; const unsigned n = (unsigned)size / (bpp * 8), want = (n + 15) / 16 * 8;
    if (lodepng::decode(raw, w, h, s, file)) throw Fail{name + ": o PNG está danificado."};
    if (s.info_png.color.colortype != LCT_PALETTE) throw Fail{name + ": salve como PNG indexado (com paleta de cores), sem converter para RGB."};
    if (w != 128 || h != want) throw Fail{name + ": o tamanho deve ser 128x" + std::to_string(want) + ", mas está " + std::to_string(w) + "x" + std::to_string(h) + "."};
    const int bd = s.info_png.color.bitdepth; Bytes o(size);
    for (unsigned t = 0; t < n; t++) for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) {
        size_t i = (t / 16 * 8 + y) * 128 + t % 16 * 8 + x, bit = i * bd; int v = raw[bit / 8] >> (8 - bd - bit % 8) & ((1 << bd) - 1);
        if (v >> bpp) throw Fail{name + ": o quadradinho da coluna " + std::to_string(t % 16 + 1) + ", linha " + std::to_string(t / 16 + 1) + " usa a cor " + std::to_string(v) + ". Neste arquivo só valem as cores de 0 a " + std::to_string((1 << bpp) - 1) + "."};
        uint8_t* b = &o[t * bpp * 8]; b[y * 2] |= (v & 1) << (7 - x); b[y * 2 + 1] |= (v >> 1 & 1) << (7 - x); if (bpp == 3) b[16 + y] |= (v >> 2 & 1) << (7 - x);
    }
    return o;
}
static std::vector<std::pair<Bytes, size_t>> banks(const Bytes& r) {
    const char* no = "Os gráficos deste jogo estão guardados de outro jeito. Extrair e remontar só funciona com jogos que usam a mesma organização do Super Mario World.";
    if (r.size() < 0x80000) throw Fail{no};
    std::vector<std::pair<Bytes, size_t>> v;
    try { for (int i = 0; i < TOTAL; i++) { size_t u = 0, pc = pcOf(r, i); Bytes d = unpack(r, pc, u); if (d.empty() || d.size() % (bppOf(i) * 8)) throw Fail{""}; v.push_back({d, u}); } }
    catch (Fail&) { throw Fail{no}; }
    return v;
}
static void checksum(Bytes& r) {
    r[0x7FDC] = r[0x7FDD] = 0xFF; r[0x7FDE] = r[0x7FDF] = 0; size_t base = 1; while (base * 2 <= r.size()) base *= 2;
    uint32_t a = 0, b = 0; for (size_t i = 0; i < r.size(); i++) (i < base ? a : b) += r[i];
    if (r.size() > base) a += b * (uint32_t)(base / (r.size() - base));
    a &= 0xFFFF; r[0x7FDC] = (uint8_t)~a; r[0x7FDD] = (uint8_t)(~a >> 8); r[0x7FDE] = (uint8_t)a; r[0x7FDF] = (uint8_t)(a >> 8);
}
static void num(Bytes& o, uint64_t n) { for (;;) { uint8_t x = n & 127; n >>= 7; if (!n) { o.push_back(x | 128); return; } o.push_back(x); n--; } }
static void put32(Bytes& o, uint32_t v) { for (int i = 0; i < 4; i++) o.push_back((uint8_t)(v >> i * 8)); }
static Bytes makeBps(const Bytes& s, const Bytes& t) {
    Bytes o{'B', 'P', 'S', '1'}, lit; num(o, s.size()); num(o, t.size()); num(o, 0);
    auto key = [](const uint8_t* p) { uint64_t k; memcpy(&k, p, 8); return k; };
    std::unordered_map<uint64_t, size_t> idx; for (size_t i = 0; i + 8 <= s.size(); i++) idx.emplace(key(&s[i]), i);
    auto run = [](const Bytes& a, size_t i, const Bytes& b, size_t j) { size_t k = 0; while (i + k < a.size() && j + k < b.size() && a[i + k] == b[j + k]) k++; return k; };
    size_t so = 0, to = 0; auto flush = [&] { if (!lit.empty()) { num(o, (lit.size() - 1) << 2 | 1); o.insert(o.end(), lit.begin(), lit.end()); lit.clear(); } };
    auto rel = [&](size_t a, size_t b) { num(o, a < b ? (uint64_t)(b - a) << 1 | 1 : (uint64_t)(a - b) << 1); };
    for (size_t i = 0; i < t.size();) {
        size_t same = run(s, i, t, i), copy = 0, rep = 0, j = 0;
        if (same < 32) { if (i + 8 <= t.size()) { auto f = idx.find(key(&t[i])); if (f != idx.end()) { j = f->second; copy = run(s, j, t, i); } } if (i && copy < 32) rep = run(t, i - 1, t, i); }
        size_t q = std::max({same, copy, rep}); if (q < 8) { lit.push_back(t[i++]); continue; }
        flush();
        if (q == same) num(o, (q - 1) << 2); else if (q == copy) { num(o, (q - 1) << 2 | 2); rel(j, so); so = j + q; } else { num(o, (q - 1) << 2 | 3); rel(i - 1, to); to = i - 1 + q; }
        i += q;
    }
    flush(); put32(o, crc32Of(s.data(), s.size())); put32(o, crc32Of(t.data(), t.size())); put32(o, crc32Of(o.data(), o.size()));
    Bytes back; if (!bpsApply(s, o, back).empty() || back != t) throw Fail{"Falha interna ao criar o patch."};
    return o;
}
static size_t place(Bytes& r, size_t& pos, const Bytes& d) {        // area nova, sem atravessar banco, com marca RATS
    if (d.size() > 0x7FF0) throw Fail{"Gráficos grandes demais."};
    if (!pos) { pos = r.size(); size_t n = std::max<size_t>(0x100000, r.size() * 2); if (n > 0x400000) throw Fail{"Não há espaço para aumentar o jogo."}; r.resize(n, 0); int k = 0; while ((1024u << k) < n) k++; r[0x7FD7] = (uint8_t)k; }
    if ((pos & 0x7FFF) + d.size() + 8 > 0x8000) pos = (pos | 0x7FFF) + 1;
    if (pos + d.size() + 8 > r.size()) throw Fail{"O espaço novo do jogo acabou."};
    unsigned t = (unsigned)d.size() - 1, c = t ^ 0xFFFF; const uint8_t h[8] = {'S', 'T', 'A', 'R', (uint8_t)t, (uint8_t)(t >> 8), (uint8_t)c, (uint8_t)(c >> 8)};
    memcpy(&r[pos], h, 8); size_t pc = pos + 8; std::copy(d.begin(), d.end(), r.begin() + pc); pos = pc + d.size(); return pc;
}
static bool hexBytes(const std::string& s, Bytes& o) {
    std::string t; for (char c : s) { if (isxdigit((unsigned char)c)) t += c; else if (!isspace((unsigned char)c)) return false; }
    if (t.size() % 2) return false; for (size_t i = 0; i < t.size(); i += 2) o.push_back((uint8_t)strtol(t.substr(i, 2).c_str(), 0, 16)); return true;
}
static void poke(Bytes& r, unsigned a, const Bytes& d, const Bytes& old, const std::string& who) {
    size_t pc = (size_t)(a >> 16 & 0x7F) << 15 | (a & 0x7FFF);
    if ((a & 0xFFFF) < 0x8000 || pc + std::max(d.size(), old.size()) > r.size()) throw Fail{who + ": o endereço $" + hex(a, 6) + " fica fora do jogo."};
    if (!std::equal(old.begin(), old.end(), r.begin() + pc)) throw Fail{who + ": os valores atuais não são os esperados."};
    std::copy(d.begin(), d.end(), r.begin() + pc);
}
std::string kitExtract(const std::string& rom, const std::string& dir) {
    try {
        Bytes r = readRom(rom); auto b = banks(r); std::error_code e; fs::create_directories(fs::u8path(dir), e);
        for (int i = 0; i < TOTAL; i++) if (i != MODE7) savePng(dir + "/GFX" + hex(i, 2) + ".png", b[i].first, bppOf(i));
        return "";
    } catch (Fail& f) { return f.why; }
}
std::string kitBuild(const std::string& rom, const std::string& dir, const std::string& outBps, const std::string& outRom, std::string& report) {
    try {
        const Bytes src = readRom(rom); Bytes r = src; size_t pos = 0; int changed = 0; report.clear(); std::error_code e; bool any = false;
        for (int i = 0; i < TOTAL; i++) any |= fs::exists(fs::u8path(dir + "/GFX" + hex(i, 2) + ".png"), e);
        if (any) {
            auto b = banks(src);
            for (int i = 0; i < TOTAL; i++) {
                std::string name = "GFX" + hex(i, 2) + ".png"; Bytes f; if (i == MODE7 || !emu::readFile(dir + "/" + name, f)) continue;
                Bytes n = loadPng(f, name, bppOf(i), b[i].first.size()); if (n == b[i].first) continue;
                Bytes z = pack(n); changed++; report += (report.empty() ? "" : ", ") + name;
                if (z.size() <= b[i].second) std::copy(z.begin(), z.end(), r.begin() + pcOf(src, i));
                else if (i >= COUNT) throw Fail{name + ": ficou detalhado demais para o espaço deste arquivo (" + std::to_string(z.size()) + " de " + std::to_string(b[i].second) + "). Simplifique alguns desenhos."};
                else { size_t pc = place(r, pos, z); r[LO + i] = (uint8_t)pc; r[HI + i] = (uint8_t)(0x80 | (pc >> 8 & 0x7F)); r[BANK + i] = (uint8_t)(pc >> 15); }
            }
        }
        std::vector<std::string> bins; if (fs::is_directory(fs::u8path(dir), e)) for (auto& f : fs::directory_iterator(fs::u8path(dir), e)) { auto n = f.path().filename().u8string(); if (n.size() > 11 && n[0] == '$' && n.substr(n.size() - 4) == ".bin") bins.push_back(n); }
        std::sort(bins.begin(), bins.end());
        for (auto& n : bins) { Bytes d; if (n.substr(1, 6).find_first_not_of("0123456789ABCDEFabcdef") != std::string::npos) throw Fail{n + ": o nome deve começar com o endereço, como $108000_nome.bin."}; if (!emu::readFile(dir + "/" + n, d)) throw Fail{"Não consegui abrir " + n + "."}; poke(r, strtoul(n.substr(1, 6).c_str(), 0, 16), d, {}, n); changed++; }
        Bytes txt; if (emu::readFile(dir + "/edicoes.txt", txt)) {
            std::string all(txt.begin(), txt.end()); size_t p = 0; int ln = 0;
            while (p < all.size()) {
                size_t q = all.find('\n', p); if (q == std::string::npos) q = all.size(); std::string l = all.substr(p, q - p); p = q + 1; ln++;
                l = l.substr(0, l.find(';')); size_t a = l.find_first_not_of(" \t\r$\xEF\xBB\xBF"); if (a == std::string::npos) continue; l = l.substr(a);
                std::string who = "edicoes.txt, linha " + std::to_string(ln); size_t c = l.find(':'); if (c == std::string::npos || c < 6 || l.substr(0, 6).find_first_not_of("0123456789ABCDEFabcdef") != std::string::npos) throw Fail{who + ": formato inválido."};
                std::string v = l.substr(c + 1); size_t eq = v.find('='); Bytes old, nw; bool ok = eq == std::string::npos ? hexBytes(v, nw) : hexBytes(v.substr(0, eq), old) && hexBytes(v.substr(eq + 1), nw);
                if (!ok || nw.empty()) throw Fail{who + ": formato inválido."}; poke(r, strtoul(l.substr(0, 6).c_str(), 0, 16), nw, old, who); changed++;
            }
        }
        if (!changed) throw Fail{"Nada foi alterado ainda. Edite um dos PNGs da pasta e tente de novo."};
        checksum(r); Bytes b = makeBps(src, r);
        if (!emu::writeFile(outBps, b.data(), b.size()) || (!outRom.empty() && !emu::writeFile(outRom, r.data(), r.size()))) throw Fail{"Não consegui gravar o resultado."};
        return "";
    } catch (Fail& f) { return f.why; }
}
std::string kitCreateBps(const std::string& a, const std::string& b, const std::string& out) {
    try {
        Bytes s = readRom(a), t = readRom(b); if (s == t) throw Fail{"Os dois jogos são iguais, então não há o que colocar no patch."};
        Bytes p = makeBps(s, t); if (!emu::writeFile(out, p.data(), p.size())) throw Fail{"Não consegui gravar o patch."}; return "";
    } catch (Fail& f) { return f.why; }
}
