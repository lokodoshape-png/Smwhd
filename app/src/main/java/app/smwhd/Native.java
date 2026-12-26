package app.smwhd;

final class Native {
    static { System.loadLibrary("smwhd"); }
    // Bits na ordem do libretro.
    static final int B = 1, Y = 1 << 1, SELECT = 1 << 2, START = 1 << 3, UP = 1 << 4, DOWN = 1 << 5,
            LEFT = 1 << 6, RIGHT = 1 << 7, A = 1 << 8, X = 1 << 9, L = 1 << 10, R = 1 << 11;

    static native boolean start(String rom, String dir, String sram, String state);
    static native void stop();
    static native void pause(boolean p);
    static native void pad(int mask);
    static native void speed(int s);
    static native void video(int scale, int aspect, boolean compare, boolean clean);
    static native boolean saveState(String path);
    static native boolean loadState(String path);
    static native boolean flush();
    static native boolean importSram(String path);
    /** Vazio se deu certo; senao, a explicacao para mostrar. */
    static native String bps(String source, String patch, String out);
    static native String kitExtract(String rom, String dir);
    static native String kitBuild(String rom, String dir, String bps, String out);
    static native void reset();
    static native String stats();
    static native void glInit();
    static native void glResize(int w, int h);
    static native void glDraw();
}
