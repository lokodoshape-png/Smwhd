#include "hd_renderer.h"
#include "snes9x/filter/xbrz.h"
#include <algorithm>
#include <cstring>

ThreadPool::ThreadPool(int n) { for (int i = 0; i < n; i++) threads.emplace_back([this] { loop(); }); }
ThreadPool::~ThreadPool() {
    { std::lock_guard<std::mutex> l(m); quit = true; }
    cv.notify_all();
    for (auto& t : threads) t.join();
}
void ThreadPool::loop() {
    std::unique_lock<std::mutex> l(m);
    for (;;) {
        cv.wait(l, [this] { return quit || next < jobs; });
        if (quit) return;
        int j = next++;
        auto* f = fn;
        l.unlock(); (*f)(j); l.lock();
        if (--pending == 0) done.notify_all();
    }
}
void ThreadPool::run(int n, const std::function<void(int)>& f) {
    std::unique_lock<std::mutex> l(m);
    fn = &f; next = 0; jobs = n; pending = n;
    cv.notify_all();
    while (next < jobs) { int j = next++; l.unlock(); f(j); l.lock(); --pending; }
    done.wait(l, [this] { return pending == 0; });
    jobs = 0;
}

static int helperCount() {
    int c = (int)std::thread::hardware_concurrency();
    return std::max(1, std::min(3, c - 2));
}
HdRenderer::HdRenderer() : pool(helperCount()) {}

// RGB565 -> 0xAABBGGRR (bytes R,G,B,A na memoria). O verde do SNES tem 5 bits.
static inline uint32_t conv(uint16_t p) {
    uint32_t r = p >> 11, g = (p >> 6) & 31, b = p & 31;
    r = (r << 3) | (r >> 2); g = (g << 3) | (g >> 2); b = (b << 3) | (b >> 2);
    return 0xFF000000u | (b << 16) | (g << 8) | r;
}

// O SNES simula cores extras com um xadrez de dois tons. Ampliado, ele vira granulado;
// aqui o miolo do xadrez passa a ser a cor media que ele representava na TV.
static void cleanDither(const std::vector<uint32_t>& s, std::vector<uint32_t>& d, int w, int h) {
    d = s;
    for (int y = 1; y < h - 1; y++)
        for (int x = 1; x < w - 1; x++) {
            const uint32_t* p = &s[y * w + x];
            const uint32_t c = *p, q = p[1];
            if (c == q || p[-1] != q || p[-w] != q || p[w] != q || ((c ^ q) >> 24) || !(c >> 24)) continue;
            if ((p[-w - 1] == c) + (p[-w + 1] == c) + (p[w - 1] == c) + (p[w + 1] == c) < 3) continue;
            uint32_t m = 0;                       // media mantida em 5 bits por canal
            for (int k = 0; k < 24; k += 8) { uint32_t v = ((c >> (k + 3) & 31) + (q >> (k + 3) & 31) + 1) >> 1; m |= (v << 3 | v >> 2) << k; }
            d[y * w + x] = 0xFF000000u | m;
        }
}

void HdRenderer::render(const RawFrame& f, int scale, bool clean) {
    const int w = f.width, h = f.height;
    if (w <= 0 || h <= 0) return;
    if (scale > 1 && w > 256) scale = std::max(2, scale / 2);
    outW = w * scale; outH = h * scale;
    out.resize((size_t)outW * outH);
    if (scale == 1) {
        for (int i = 0; i < w * h; i++) out[i] = conv(f.full[i]);
        return;
    }
    bgSrc.resize((size_t)w * h);
    const auto& base = f.layered ? f.plate : f.full;
    for (int i = 0; i < w * h; i++) bgSrc[i] = conv(base[i]);

    int y0 = h, y1 = 0;
    if (f.layered) {
        objSrc.resize((size_t)w * h);
        objOut.resize((size_t)outW * outH);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++) {
                int i = y * w + x;
                if (f.obj[i]) { objSrc[i] = conv(f.full[i]); y0 = std::min(y0, y); y1 = y + 1; }
                else objSrc[i] = 0;
            }
        y0 = std::max(0, y0 - 1); y1 = std::min(h, y1 + 1);
    }
    if (clean) {
        cleanDither(bgSrc, tmp, w, h); bgSrc.swap(tmp);
        if (f.layered && y0 < y1) { cleanDither(objSrc, tmp, w, h); objSrc.swap(tmp); }
    }
    const int slices = 8;
    pool.run(slices, [&](int s) {
        int a = h * s / slices, b = h * (s + 1) / slices;
        xbrz::scale(scale, bgSrc.data(), out.data(), w, h, xbrz::ColorFormat::RGB, xbrz::ScalerCfg(), a, b);
        if (!f.layered || y0 >= y1) return;
        a = std::max(a, y0); b = std::min(b, y1);
        if (a >= b) return;
        xbrz::scale(scale, objSrc.data(), objOut.data(), w, h, xbrz::ColorFormat::ARGB_UNBUFFERED, xbrz::ScalerCfg(), a, b);
        for (size_t i = (size_t)a * scale * outW, e = (size_t)b * scale * outW; i < e; i++) {
            uint32_t o = objOut[i], al = o >> 24;
            if (!al) continue;
            if (al == 255) { out[i] = o; continue; }
            uint32_t d = out[i], ia = 255 - al;
            uint32_t rb = ((o & 0xFF00FF) * al + (d & 0xFF00FF) * ia + 0x800080) >> 8 & 0xFF00FF;
            uint32_t g = ((o & 0xFF00) * al + (d & 0xFF00) * ia + 0x8000) >> 8 & 0xFF00;
            out[i] = 0xFF000000u | rb | g;
        }
    });
}
