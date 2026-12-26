// SMWHD - renderizador HD por camadas.
#pragma once
#include <cstdint>
#include <condition_variable>
#include <functional>
#include <mutex>
#include <thread>
#include <vector>

struct RawFrame {
    int width = 0, height = 0;
    bool layered = false;             // false: quadro em alta resolucao nativa (512 px), sem camadas
    std::vector<uint16_t> full;       // imagem final do SNES (RGB565)
    std::vector<uint16_t> plate;      // mesma imagem sem sprites
    std::vector<uint8_t> obj;         // 1 onde o pixel visivel pertence a um sprite
};

class ThreadPool {
public:
    explicit ThreadPool(int n);
    ~ThreadPool();
    void run(int jobs, const std::function<void(int)>& fn);
private:
    void loop();
    std::vector<std::thread> threads;
    std::mutex m;
    std::condition_variable cv, done;
    const std::function<void(int)>* fn = nullptr;
    int jobs = 0, next = 0, pending = 0;
    bool quit = false;
};

class HdRenderer {
public:
    HdRenderer();
    // scale 1 = pixels originais; 2..6 = HD. A saida e RGBA (bytes R,G,B,A).
    void render(const RawFrame& f, int scale, bool clean = false);   // clean: desfaz o pontilhado
    const uint32_t* pixels() const { return out.data(); }
    int width() const { return outW; }
    int height() const { return outH; }
private:
    ThreadPool pool;
    std::vector<uint32_t> bgSrc, objSrc, objOut, tmp, out;
    int outW = 0, outH = 0;
};
