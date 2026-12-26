// SMWHD - parte nativa do app: laco de emulacao, audio (AAudio) e video (OpenGL ES 2).
#include "bps.h"
#include "kit.h"
#include "emu.h"
#include <GLES2/gl2.h>
#include <aaudio/AAudio.h>
#include <android/log.h>
#include <atomic>
#include <cmath>
#include <cstring>
#include <jni.h>
#include <memory>
#include <time.h>
#define LOG(...) __android_log_print(ANDROID_LOG_INFO, "smwhd", __VA_ARGS__)

// ---------- audio: anel de um produtor e um consumidor, reamostrado no callback ----------
static constexpr uint32_t RING = 16384;             // quadros estereo, potencia de 2
static int16_t ring[RING * 2];
static std::atomic<uint32_t> wr{0}, rd{0};
static std::atomic<bool> mute{true}, audioDead{false};
static double srcRate = 32040, frac = 0;
static bool primed = false;
static AAudioStream* stream = nullptr;

static void pushAudio(const int16_t* d, size_t n) {
    uint32_t w = wr.load(std::memory_order_relaxed), r = rd.load(std::memory_order_acquire);
    for (size_t i = 0; i < n && w - r < RING - 1; i++, w++) {
        ring[(w % RING) * 2] = d[i * 2]; ring[(w % RING) * 2 + 1] = d[i * 2 + 1];
    }
    wr.store(w, std::memory_order_release);
}
static aaudio_data_callback_result_t audioCb(AAudioStream* s, void*, void* buf, int32_t n) {
    int16_t* o = (int16_t*)buf;
    uint32_t r = rd.load(std::memory_order_relaxed), w = wr.load(std::memory_order_acquire);
    const double target = srcRate * 0.065;
    if (mute || w - r < 8) primed = false;
    else if (w - r > target) primed = true;
    if (!primed) {
        if (mute) rd.store(w, std::memory_order_release);
        memset(o, 0, n * 4);
        return AAUDIO_CALLBACK_RESULT_CONTINUE;
    }
    if (w - r > target * 4) r = w - (uint32_t)target;            // atraso acumulado: descarta
    double adj = std::max(-1.0, std::min(1.0, ((double)(w - r) - target) / target)) * 0.005;
    double step = srcRate / AAudioStream_getSampleRate(s) * (1 + adj);
    for (int i = 0; i < n; i++) {
        if (w - r < 2) { o[i * 2] = o[i * 2 + 1] = 0; continue; }
        const int16_t *a = &ring[(r % RING) * 2], *b = &ring[((r + 1) % RING) * 2];
        o[i * 2] = (int16_t)(a[0] + (b[0] - a[0]) * frac);
        o[i * 2 + 1] = (int16_t)(a[1] + (b[1] - a[1]) * frac);
        for (frac += step; frac >= 1; frac -= 1) if (w - r > 1) r++;
    }
    rd.store(r, std::memory_order_release);
    return AAUDIO_CALLBACK_RESULT_CONTINUE;
}
static void audioErr(AAudioStream*, void*, aaudio_result_t) { audioDead = true; }  // ex.: fone desconectado
static void closeAudio() {
    if (stream) { AAudioStream_requestStop(stream); AAudioStream_close(stream); stream = nullptr; }
}
static void openAudio() {
    AAudioStreamBuilder* b;
    if (AAudio_createStreamBuilder(&b) != AAUDIO_OK) return;
    AAudioStreamBuilder_setFormat(b, AAUDIO_FORMAT_PCM_I16);
    AAudioStreamBuilder_setChannelCount(b, 2);
    AAudioStreamBuilder_setPerformanceMode(b, AAUDIO_PERFORMANCE_MODE_LOW_LATENCY);
    AAudioStreamBuilder_setDataCallback(b, audioCb, nullptr);
    AAudioStreamBuilder_setErrorCallback(b, audioErr, nullptr);
    if (AAudioStreamBuilder_openStream(b, &stream) != AAUDIO_OK) stream = nullptr;
    AAudioStreamBuilder_delete(b);
    audioDead = false;
    if (stream) {
        AAudioStream_setBufferSizeInFrames(stream, AAudioStream_getFramesPerBurst(stream) * 3);
        AAudioStream_requestStart(stream);
        LOG("audio %d Hz", AAudioStream_getSampleRate(stream));
    } else LOG("sem audio");
}

// ---------- laco de emulacao ----------
static std::thread emuThread;
static std::atomic<bool> running{false}, paused{false};
static std::atomic<int> speed{1};
static std::atomic<uint16_t> padMask{0};
static std::mutex cmdM; static std::condition_variable cmdCv;
static std::function<bool()> cmd; static bool cmdDone = true, cmdRes = false;
static std::string sramPath;
static std::mutex frameM; static RawFrame shared; static uint64_t frameNo = 0;
static std::atomic<int> cntEmu{0}, cntDraw{0}; static std::atomic<float> hdMs{0};

static bool onEmu(std::function<bool()> f) {
    std::unique_lock<std::mutex> l(cmdM);
    if (!running) return false;
    cmd = std::move(f); cmdDone = false;
    cmdCv.notify_all();
    cmdCv.wait(l, [] { return cmdDone; });
    return cmdRes;
}
static int64_t nowNs() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000000000LL + t.tv_nsec; }

static void loop() {
    openAudio();
    const double period = 1e9 / emu::fps();
    double next = (double)nowNs(); int since = 0;
    while (running) {
        {
            std::unique_lock<std::mutex> l(cmdM);
            if (paused) {
                mute = true;
                cmdCv.wait(l, [] { return !paused || !cmdDone || !running; });
                next = (double)nowNs();
            }
            if (!cmdDone) { cmdRes = cmd(); cmdDone = true; cmdCv.notify_all(); }
            if (paused || !running) continue;
        }
        mute = speed != 1;
        if (audioDead) { closeAudio(); openAudio(); }
        emu::pad[0] = padMask;
        emu::runFrame();
        cntEmu++;
        { std::lock_guard<std::mutex> l(frameM); shared = emu::frame(); frameNo++; }
        if (++since >= 120) { since = 0; emu::saveSram(sramPath); }
        next += period / speed;
        double late = (double)nowNs() - next;
        if (late > 1e8) next = (double)nowNs();                  // ficou muito para tras: nao tenta recuperar
        else if (late < 0) {
            int64_t t = (int64_t)next; timespec ts{(time_t)(t / 1000000000LL), (long)(t % 1000000000LL)};
            clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, nullptr);
        }
    }
    closeAudio();
}

// ---------- video ----------
static GLuint prog = 0, tex[2]; static GLint uRect, uTex;
static int viewW, viewH, texW[2], texH[2]; static uint64_t drawn = 0;
static std::atomic<int> scaleOpt{4}, aspectOpt{0}; static std::atomic<bool> compare{false}, cleanOpt{true}, dirty{true};
static std::unique_ptr<HdRenderer> hd, orig;

static GLuint shader(GLenum t, const char* s) {
    GLuint h = glCreateShader(t); glShaderSource(h, 1, &s, nullptr); glCompileShader(h);
    GLint ok; glGetShaderiv(h, GL_COMPILE_STATUS, &ok);
    if (!ok) { char b[512]; glGetShaderInfoLog(h, 512, nullptr, b); LOG("shader: %s", b); }
    return h;
}
static void upload(int i, const HdRenderer& r) {
    glBindTexture(GL_TEXTURE_2D, tex[i]);
    if (texW[i] != r.width() || texH[i] != r.height()) {
        texW[i] = r.width(); texH[i] = r.height();
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, texW[i], texH[i], 0, GL_RGBA, GL_UNSIGNED_BYTE, r.pixels());
    } else glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, texW[i], texH[i], GL_RGBA, GL_UNSIGNED_BYTE, r.pixels());
}
static void quad(int i) { glBindTexture(GL_TEXTURE_2D, tex[i]); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); }

#define JF(ret, name, ...) extern "C" JNIEXPORT ret JNICALL Java_app_smwhd_Native_##name(JNIEnv* e, jclass, ##__VA_ARGS__)
static std::string str(JNIEnv* e, jstring s) { const char* c = e->GetStringUTFChars(s, nullptr); std::string r(c); e->ReleaseStringUTFChars(s, c); return r; }

JF(void, glInit) {
    prog = glCreateProgram();
    glAttachShader(prog, shader(GL_VERTEX_SHADER,
        "attribute vec2 p;varying vec2 t;uniform vec4 r;void main(){t=vec2(p.x,1.0-p.y);gl_Position=vec4(r.xy+p*r.zw,0.0,1.0);}"));
    glAttachShader(prog, shader(GL_FRAGMENT_SHADER,
        "precision mediump float;varying highp vec2 t;uniform sampler2D s;void main(){gl_FragColor=vec4(texture2D(s,t).rgb,1.0);}"));
    glBindAttribLocation(prog, 0, "p"); glLinkProgram(prog); glUseProgram(prog);
    uRect = glGetUniformLocation(prog, "r"); uTex = glGetUniformLocation(prog, "s"); glUniform1i(uTex, 0);
    glGenTextures(2, tex);
    for (int i = 0; i < 2; i++) {
        glBindTexture(GL_TEXTURE_2D, tex[i]);
        GLint f = i ? GL_NEAREST : GL_LINEAR;
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, f); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, f);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        texW[i] = texH[i] = 0;
    }
    static const GLfloat v[] = {0, 0, 1, 0, 0, 1, 1, 1};
    glEnableVertexAttribArray(0); glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, v);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
    if (!hd) { hd.reset(new HdRenderer); orig.reset(new HdRenderer); }
    dirty = true;
}
JF(void, glResize, jint w, jint h) { viewW = w; viewH = h; }
JF(void, glDraw) {
    static RawFrame f; bool fresh = false;
    {
        std::lock_guard<std::mutex> l(frameM);
        if (frameNo && (frameNo != drawn || dirty)) { f = shared; drawn = frameNo; dirty = false; fresh = true; }
    }
    int sc = scaleOpt; bool cmp = compare && sc > 1;
    if (fresh) {
        int64_t t = nowNs();
        if (sc > 1) { hd->render(f, sc, cleanOpt); upload(0, *hd); hdMs = (nowNs() - t) / 1e6f; }
        if (sc == 1 || cmp) { orig->render(f, 1); upload(1, *orig); }
        cntDraw++;
    }
    glViewport(0, 0, viewW, viewH); glDisable(GL_SCISSOR_TEST);
    glClearColor(0, 0, 0, 1); glClear(GL_COLOR_BUFFER_BIT);
    if (!f.width || !viewW) return;
    // 4:3 e a proporcao da TV; "pixels quadrados" usa 256 x altura.
    int lines = f.height > 239 ? f.height / 2 : f.height;
    float ar = aspectOpt == 1 ? 256.f / lines : 4.f / 3.f * 224.f / lines;
    float w = viewW, h = w / ar;
    if (h > viewH) { h = viewH; w = h * ar; }
    float sx = 2 * w / viewW, sy = 2 * h / viewH;
    bool portrait = viewH > viewW;                               // em pe, a imagem fica no alto e os botoes embaixo
    float y = portrait ? 1 - sy - 2 * 0.07f : -sy / 2;
    glUniform4f(uRect, -sx / 2, y, sx, sy);
    int full = sc > 1 ? 0 : 1;
    quad(full);
    if (cmp) {
        glEnable(GL_SCISSOR_TEST);
        glScissor(0, 0, viewW / 2, viewH); quad(1);
        glScissor(viewW / 2 - 2, (int)((y + 1) / 2 * viewH), 4, (int)h); glClearColor(1, 1, 1, 1); glClear(GL_COLOR_BUFFER_BIT);
        glDisable(GL_SCISSOR_TEST);
    }
}
JF(jboolean, start, jstring rom, jstring dir, jstring sram, jstring state) {
    if (running) return false;
    { std::lock_guard<std::mutex> l(frameM); frameNo = 0; drawn = 0; }
    emu::onAudio = pushAudio;
    if (!emu::load(str(e, rom), str(e, dir))) return false;
    sramPath = str(e, sram); emu::loadSram(sramPath);
    if (state) emu::loadState(str(e, state));
    srcRate = emu::sampleRate(); speed = 1; padMask = 0; paused = false; running = true;
    emuThread = std::thread(loop);
    return true;
}
JF(void, stop) {
    if (!running) return;
    { std::lock_guard<std::mutex> l(cmdM); running = false; }
    cmdCv.notify_all(); emuThread.join();
    emu::saveSram(sramPath); emu::unload();
}
JF(void, pause, jboolean p) { { std::lock_guard<std::mutex> l(cmdM); paused = p; } cmdCv.notify_all(); }
JF(void, pad, jint m) { padMask = (uint16_t)m; }
JF(void, speed, jint s) { speed = std::max(1, (int)s); }
JF(void, video, jint sc, jint aspect, jboolean cmp, jboolean clean) { cleanOpt = clean; scaleOpt = sc; aspectOpt = aspect; compare = cmp; dirty = true; }
JF(jboolean, saveState, jstring p) { auto s = str(e, p); return onEmu([s] { return emu::saveState(s); }); }
JF(jboolean, loadState, jstring p) { auto s = str(e, p); return onEmu([s] { return emu::loadState(s); }); }
JF(jboolean, flush) { return onEmu([] { return emu::saveSram(sramPath); }); }
JF(jboolean, importSram, jstring p) {
    auto s = str(e, p);
    return onEmu([s] { if (!emu::loadSram(s)) return false; remove(s.c_str()); remove(sramPath.c_str());
                       emu::reset(); std::string t = sramPath; emu::forceSram(t); return true; });
}
JF(jstring, bps, jstring src, jstring patch, jstring out) { return e->NewStringUTF(bpsApplyFile(str(e, src), str(e, patch), str(e, out)).c_str()); }
JF(jstring, kitExtract, jstring rom, jstring dir) { return e->NewStringUTF(kitExtract(str(e, rom), str(e, dir)).c_str()); }
JF(jstring, kitBuild, jstring rom, jstring dir, jstring bps, jstring out) { std::string r; return e->NewStringUTF(kitBuild(str(e, rom), str(e, dir), str(e, bps), str(e, out), r).c_str()); }
JF(void, reset) { onEmu([] { emu::reset(); return true; }); }
JF(jstring, stats) {
    char b[96]; snprintf(b, sizeof b, "%d/%d qps  HD %.1f ms", cntEmu.exchange(0), cntDraw.exchange(0), hdMs.load());
    return e->NewStringUTF(b);
}
