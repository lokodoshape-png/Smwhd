#include "emu.h"
#include "snes9x/libretro/libretro.h"
#include "snes9x/snes9x.h"
#include "snes9x/gfx.h"
#include <cstdarg>
#include <cstdio>
#include <cstring>
#ifdef _WIN32
#include <windows.h>
#include <io.h>
static std::wstring wide(const std::string& s) { int n = MultiByteToWideChar(CP_UTF8, 0, s.c_str(), -1, 0, 0); std::wstring w(n, 0); MultiByteToWideChar(CP_UTF8, 0, s.c_str(), -1, &w[0], n); return w; }
static FILE* openFile(const std::string& p, const char* m) { return _wfopen(wide(p).c_str(), wide(m).c_str()); }
static bool replaceFile(const std::string& a, const std::string& b) { return MoveFileExW(wide(a).c_str(), wide(b).c_str(), MOVEFILE_REPLACE_EXISTING); }
static void dropFile(const std::string& p) { _wremove(wide(p).c_str()); }
static void syncFile(FILE* f) { _commit(_fileno(f)); }
#else
#include <unistd.h>
static FILE* openFile(const std::string& p, const char* m) { return fopen(p.c_str(), m); }
static bool replaceFile(const std::string& a, const std::string& b) { return rename(a.c_str(), b.c_str()) == 0; }
static void dropFile(const std::string& p) { remove(p.c_str()); }
static void syncFile(FILE* f) { fsync(fileno(f)); }
#endif
#include <algorithm>
extern uint16* HDPlate;
extern bool8 HDLayersEnabled, HDLayersValid;

namespace emu {
void (*onAudio)(const int16_t*, size_t) = nullptr;
uint16_t pad[2];
static RawFrame cur;
static std::string dir;
static std::vector<uint8_t> rom, sramSeen;
static bool inited = false, loaded = false;

static bool env(unsigned cmd, void* data) {
    switch (cmd) {
        case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT: return *(retro_pixel_format*)data == RETRO_PIXEL_FORMAT_RGB565;
        case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
        case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY: *(const char**)data = dir.c_str(); return true;
        case RETRO_ENVIRONMENT_GET_VARIABLE: ((retro_variable*)data)->value = nullptr; return false;
        default: return false;
    }
}
static void video(const void* data, unsigned w, unsigned h, size_t pitch) {
    if (!data) return;
    const uint16_t* src = (const uint16_t*)data;
    const ptrdiff_t off = src - GFX.Screen;
    const size_t stride = pitch / 2;
    cur.width = w; cur.height = h;
    cur.layered = HDLayersValid && w == 256 && h <= 239 && off >= 0;
    cur.full.resize(w * h);
    for (unsigned y = 0; y < h; y++) memcpy(&cur.full[y * w], src + y * stride, w * 2);
    if (!cur.layered) return;
    cur.plate.resize(w * h); cur.obj.resize(w * h);
    for (unsigned y = 0; y < h; y++) {
        memcpy(&cur.plate[y * w], HDPlate + off + y * stride, w * 2);
        const uint8_t* z = GFX.ZBuffer + off + y * stride;
        // Sprites gravam profundidade 36/40/44/48; nenhum plano de fundo usa multiplos de 4.
        for (unsigned x = 0; x < w; x++) cur.obj[y * w + x] = z[x] >= 36 && !(z[x] & 3);
    }
}
static size_t audio(const int16_t* d, size_t n) { if (onAudio) onAudio(d, n); return n; }
static void audio1(int16_t l, int16_t r) { int16_t s[2] = {l, r}; audio(s, 1); }
static void poll() {}
static int16_t input(unsigned port, unsigned dev, unsigned, unsigned id) {
    if (port > 1 || (dev & RETRO_DEVICE_MASK) != RETRO_DEVICE_JOYPAD) return 0;
    if (id == RETRO_DEVICE_ID_JOYPAD_MASK) return (int16_t)pad[port];
    return id < 16 ? (pad[port] >> id) & 1 : 0;
}
bool readFile(const std::string& p, std::vector<uint8_t>& v) {
    FILE* f = openFile(p, "rb");
    if (!f) return false;
    fseek(f, 0, SEEK_END); long n = ftell(f); rewind(f);
    v.resize(n > 0 ? n : 0);
    bool ok = n > 0 && fread(v.data(), 1, n, f) == (size_t)n;
    fclose(f);
    return ok;
}
// Escreve num arquivo temporario e troca no fim: uma queda nao corrompe o save.
bool writeFile(const std::string& p, const void* d, size_t n) {
    std::string t = p + ".tmp";
    FILE* f = openFile(t, "wb");
    if (!f) return false;
    bool ok = fwrite(d, 1, n, f) == n;
    ok = fflush(f) == 0 && ok; syncFile(f);
    ok = fclose(f) == 0 && ok;
    if (!ok || !replaceFile(t, p)) { dropFile(t); return false; }
    return true;
}
bool load(const std::string& path, const std::string& saveDir) {
    unload();
    dir = saveDir;
    if (!readFile(path, rom) || rom.size() < 0x8000) return false;
    if (!inited) {
        retro_set_environment(env); retro_set_video_refresh(video);
        retro_set_audio_sample(audio1); retro_set_audio_sample_batch(audio);
        retro_set_input_poll(poll); retro_set_input_state(input);
        retro_init(); inited = true;
    }
    HDLayersEnabled = TRUE;
    pad[0] = pad[1] = 0;
    retro_game_info gi{path.c_str(), rom.data(), rom.size(), nullptr};
    loaded = retro_load_game(&gi);
    if (loaded) retro_set_controller_port_device(0, RETRO_DEVICE_JOYPAD);
    sramSeen.clear();
    return loaded;
}
void unload() { if (loaded) { retro_unload_game(); loaded = false; } }
void reset() { if (loaded) retro_reset(); }
void runFrame() { if (loaded) retro_run(); }
const RawFrame& frame() { return cur; }
static retro_system_av_info av() { retro_system_av_info i; retro_get_system_av_info(&i); return i; }
double fps() { return av().timing.fps; }
double sampleRate() { return av().timing.sample_rate; }
bool saveState(const std::string& p) {
    if (!loaded) return false;
    std::vector<uint8_t> b(retro_serialize_size());
    return retro_serialize(b.data(), b.size()) && writeFile(p, b.data(), b.size());
}
bool loadState(const std::string& p) {
    std::vector<uint8_t> b;
    return loaded && readFile(p, b) && retro_unserialize(b.data(), b.size());
}
bool loadSram(const std::string& p) {
    std::vector<uint8_t> b;
    size_t n = loaded ? retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) : 0;
    void* m = n ? retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) : nullptr;
    if (!m) return false;
    bool ok = readFile(p, b);
    if (ok) memcpy(m, b.data(), std::min(n, b.size()));
    sramSeen.assign((uint8_t*)m, (uint8_t*)m + n);
    return ok;
}
bool saveSram(const std::string& p) {
    size_t n = loaded ? retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) : 0;
    uint8_t* m = n ? (uint8_t*)retro_get_memory_data(RETRO_MEMORY_SAVE_RAM) : nullptr;
    if (!m || (sramSeen.size() == n && !memcmp(sramSeen.data(), m, n))) return true;
    if (!writeFile(p, m, n)) return false;
    sramSeen.assign(m, m + n);
    return true;
}
void forceSram(const std::string& p) { sramSeen.clear(); saveSram(p); }
}
