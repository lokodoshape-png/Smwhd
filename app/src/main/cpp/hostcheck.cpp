// Verificacao fora do Android: roda uma ROM e grava quadros originais e HD (PPM).
// uso: hostcheck rom quadros prefixo [escala] [mascaraDeBotoes]
#include "emu.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <string>
static size_t audioFrames; static long audioPeak;
static void snd(const int16_t* d, size_t n) { audioFrames += n; for (size_t i = 0; i < n * 2; i++) audioPeak = std::max(audioPeak, labs((long)d[i])); }
static void ppm(const std::string& p, const HdRenderer& r) {
    FILE* f = fopen(p.c_str(), "wb"); fprintf(f, "P6 %d %d 255\n", r.width(), r.height());
    for (int i = 0; i < r.width() * r.height(); i++) fwrite(&r.pixels()[i], 1, 3, f);
    fclose(f);
}
int main(int c, char** v) {
    if (c < 4) return 2;
    emu::onAudio = snd;
    if (!emu::load(v[1], "/tmp")) { puts("FALHOU ao carregar"); return 1; }
    int n = atoi(v[2]), sc = c > 4 ? atoi(v[4]) : 4; std::string out = v[3];
    using C = std::chrono::steady_clock; auto t = C::now();
    for (int i = 0; i < n; i++) { emu::pad[0] = c > 5 && i % 60 > 30 ? strtol(v[5], 0, 0) : 0; emu::runFrame(); }
    double ms = std::chrono::duration<double, std::milli>(C::now() - t).count() / n;
    RawFrame f = emu::frame();
    // estado: salvar, avancar, voltar, avancar de novo => mesma imagem
    bool ok = emu::saveState(out + ".st");
    for (int i = 0; i < 30; i++) emu::runFrame(); auto a = emu::frame().full;
    ok = ok && emu::loadState(out + ".st");
    for (int i = 0; i < 30; i++) emu::runFrame(); ok = ok && a == emu::frame().full;
    HdRenderer r; r.render(f, 1); ppm(out + "_orig.ppm", r);
    t = C::now(); for (int i = 0; i < 20; i++) r.render(f, sc, true);
    double up = std::chrono::duration<double, std::milli>(C::now() - t).count() / 20; ppm(out + "_hd.ppm", r);
    int obj = 0, bad = 0;
    if (f.layered) for (size_t i = 0; i < f.obj.size(); i++) { obj += f.obj[i]; bad += !f.obj[i] && f.plate[i] != f.full[i]; }
    printf("%dx%d camadas=%d pixelsSprite=%d divergenciaFundo=%d emu=%.2fms hd=%.2fms fps=%.4f taxa=%.0f audio=%zu pico=%ld estado=%s\n",
        f.width, f.height, f.layered, obj, bad, ms, up, emu::fps(), emu::sampleRate(), audioFrames, audioPeak, ok ? "ok" : "FALHA");
    return !ok;
}
