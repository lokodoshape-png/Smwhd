package app.smwhd;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.opengl.GLSurfaceView;
import android.os.Bundle;
import android.view.Gravity;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.text.DateFormat;
import java.util.Date;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

public class GameActivity extends Activity implements PadView.Listener {
    private GLSurfaceView gl;
    private PadView pad;
    private FrameLayout root;
    private View menu;
    private SharedPreferences prefs;
    private String id;
    private boolean started;
    private int touch, keys, axes, speed = 1;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        prefs = getSharedPreferences("video", MODE_PRIVATE);
        id = getIntent().getStringExtra("id");
        if (id == null) { finish(); return; }
        File rom = new File(Library.roms(this), id + ".sfc"), auto = Library.state(this, id, "auto");
        boolean resume = (b != null || getIntent().getBooleanExtra("resume", false)) && auto.exists();
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (android.os.Build.VERSION.SDK_INT >= 28)
            getWindow().getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        started = Native.start(rom.getPath(), Library.saves(this).getPath(), Library.sram(this, id).getPath(), resume ? auto.getPath() : null);
        if (!started) {
            new AlertDialog.Builder(this).setTitle("Não deu para abrir").setMessage("Esse arquivo não parece ser um jogo de SNES válido.")
                    .setPositiveButton("Voltar", null).setOnDismissListener(d -> finish()).show();
            return;
        }
        applyVideo();
        root = new FrameLayout(this);
        gl = new GLSurfaceView(this);
        gl.setEGLContextClientVersion(2);
        gl.setPreserveEGLContextOnPause(true);
        gl.setRenderer(new GLSurfaceView.Renderer() {
            @Override public void onSurfaceCreated(GL10 g, EGLConfig c) { Native.glInit(); }
            @Override public void onSurfaceChanged(GL10 g, int w, int h) { Native.glResize(w, h); }
            @Override public void onDrawFrame(GL10 g) { Native.glDraw(); }
        });
        root.addView(gl);
        pad = new PadView(this, this);
        pad.alpha = prefs.getFloat("alpha", .55f);
        root.addView(pad);
        setContentView(root);
        if (getIntent().getBooleanExtra("stats", false)) root.postDelayed(new Runnable() {
            @Override public void run() { android.util.Log.i("smwhd", "STATS/2s " + Native.stats()); if (started) root.postDelayed(this, 2000); }
        }, 2000);
    }
    private void applyVideo() { Native.video(prefs.getInt("scale", 4), prefs.getInt("aspect", 0), prefs.getBoolean("compare", false), prefs.getBoolean("clean", true)); }

    @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f);
        if (f) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override protected void onResume() { super.onResume(); if (started) { gl.onResume(); Native.pause(menu != null); } }
    @Override protected void onPause() {
        super.onPause();
        if (!started) return;
        touch = keys = axes = 0; send();
        Native.pause(true);
        Native.flush();
        Native.saveState(Library.state(this, id, "auto").getPath());
        gl.onPause();
    }
    @Override protected void onDestroy() { super.onDestroy(); if (started) { started = false; Native.stop(); } }

    // ----- comandos -----
    private void send() { Native.pad(touch | keys | axes); }
    @Override public void onPad(int m) { touch = m; send(); }
    @Override public void onMenu() { openMenu(); }
    @Override public void onBackPressed() { if (menu != null) closeMenu(); else openMenu(); }

    private static int bit(int k) {
        switch (k) {
            case KeyEvent.KEYCODE_DPAD_UP: return Native.UP;
            case KeyEvent.KEYCODE_DPAD_DOWN: return Native.DOWN;
            case KeyEvent.KEYCODE_DPAD_LEFT: return Native.LEFT;
            case KeyEvent.KEYCODE_DPAD_RIGHT: return Native.RIGHT;
            // Pela posicao fisica: o botao de baixo do controle e o B do SNES.
            case KeyEvent.KEYCODE_BUTTON_A: case KeyEvent.KEYCODE_Z: return Native.B;
            case KeyEvent.KEYCODE_BUTTON_B: case KeyEvent.KEYCODE_X: return Native.A;
            case KeyEvent.KEYCODE_BUTTON_X: case KeyEvent.KEYCODE_A: return Native.Y;
            case KeyEvent.KEYCODE_BUTTON_Y: case KeyEvent.KEYCODE_S: return Native.X;
            case KeyEvent.KEYCODE_BUTTON_L1: case KeyEvent.KEYCODE_Q: return Native.L;
            case KeyEvent.KEYCODE_BUTTON_R1: case KeyEvent.KEYCODE_W: return Native.R;
            case KeyEvent.KEYCODE_BUTTON_START: case KeyEvent.KEYCODE_ENTER: return Native.START;
            case KeyEvent.KEYCODE_BUTTON_SELECT: case KeyEvent.KEYCODE_SPACE: return Native.SELECT;
            default: return 0;
        }
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getKeyCode() == KeyEvent.KEYCODE_BUTTON_MODE && e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) { onBackPressed(); return true; }
        int b = bit(e.getKeyCode());
        if (b == 0 || menu != null || !started) return super.dispatchKeyEvent(e);
        if (e.getAction() == KeyEvent.ACTION_DOWN) keys |= b; else keys &= ~b;
        if (e.isFromSource(InputDevice.SOURCE_GAMEPAD) && pad.getVisibility() == View.VISIBLE) pad.setVisibility(View.GONE);
        send();
        return true;
    }
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if (!e.isFromSource(InputDevice.SOURCE_JOYSTICK) || menu != null || !started) return super.dispatchGenericMotionEvent(e);
        float x = e.getAxisValue(MotionEvent.AXIS_HAT_X), y = e.getAxisValue(MotionEvent.AXIS_HAT_Y);
        if (x == 0) x = e.getAxisValue(MotionEvent.AXIS_X);
        if (y == 0) y = e.getAxisValue(MotionEvent.AXIS_Y);
        axes = (x < -.45f ? Native.LEFT : x > .45f ? Native.RIGHT : 0) | (y < -.45f ? Native.UP : y > .45f ? Native.DOWN : 0);
        if (axes != 0) pad.setVisibility(View.GONE);
        send();
        return true;
    }
    @Override public boolean dispatchTouchEvent(MotionEvent e) {
        if (pad != null && pad.getVisibility() != View.VISIBLE && menu == null) pad.setVisibility(View.VISIBLE);
        return super.dispatchTouchEvent(e);
    }

    // ----- menu, centralizado na tela -----
    private void closeMenu() { root.removeView(menu); menu = null; pad.setVisibility(View.VISIBLE); Native.pause(false); }
    private void openMenu() {
        if (!started) return;
        touch = keys = axes = 0; send();
        Native.pause(true);
        if (menu != null) root.removeView(menu);
        pad.setVisibility(View.GONE);
        FrameLayout shade = new FrameLayout(this);
        shade.setBackgroundColor(0x8016304F);
        shade.setOnClickListener(v -> closeMenu());
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        int p = Ui.dp(this, 18);
        c.setPadding(p, p, p, p);
        c.setBackground(Ui.box(this, Ui.PAPER, 24));
        c.setClickable(true);

        LinearLayout top = new LinearLayout(this);
        TextView go = Ui.button(this, "Continuar", Ui.BLUE, 0xFFFFFFFF, v -> closeMenu());
        top.addView(go, Ui.lp(this, 0, 1, 0, 0, 8, 0));
        top.addView(Ui.button(this, "Sair do jogo", Ui.MIST, Ui.BLUE, v -> finish()), Ui.lp(this, 0, 1, 0, 0, 0, 0));
        c.addView(top);

        Settings.title(this, c, "Salvar e carregar");
        DateFormat df = DateFormat.getDateTimeInstance(DateFormat.SHORT, DateFormat.SHORT);
        for (int i = 1; i <= 3; i++) {
            File f = Library.state(this, id, "" + i);
            LinearLayout r = new LinearLayout(this);
            r.setGravity(Gravity.CENTER_VERTICAL);
            LinearLayout txt = new LinearLayout(this);
            txt.setOrientation(LinearLayout.VERTICAL);
            txt.addView(Ui.text(this, "Espaço " + i, 15, Ui.INK, true));
            txt.addView(Ui.text(this, f.exists() ? df.format(new Date(f.lastModified())) : "Vazio", 13, Ui.SOFT, false));
            r.addView(txt, Ui.lp(this, 0, 1, 0, 0, 8, 0));
            r.addView(Ui.button(this, "Salvar", Ui.AQUA, 0xFFFFFFFF, v -> {
                toast(Native.saveState(f.getPath()) ? "Jogo salvo" : "Não consegui salvar"); openMenu();
            }), Ui.lp(this, -2, 0, 0, 0, 8, 0));
            TextView ld = Ui.button(this, "Carregar", Ui.MIST, Ui.BLUE, v -> {
                if (Native.loadState(f.getPath())) closeMenu(); else toast("Não consegui carregar");
            });
            ld.setEnabled(f.exists()); if (!f.exists()) ld.setAlpha(.4f);
            r.addView(ld);
            c.addView(r, Ui.lp(this, -1, 0, 0, 0, 0, 8));
        }

        Settings.image(this, c, prefs, this::applyVideo);

        Settings.title(this, c, "Velocidade");
        Settings.choice(this, c, new String[]{"Normal", "Rápida 2x"}, speed - 1, i -> { speed = i + 1; Native.speed(speed); });
        Settings.buttons(this, c, prefs, () -> { pad.alpha = prefs.getFloat("alpha", .55f); pad.invalidate(); });

        Settings.title(this, c, "Progresso do cartucho");
        LinearLayout io = new LinearLayout(this);
        io.addView(Ui.button(this, "Importar .srm", Ui.MIST, Ui.BLUE, v -> startActivityForResult(
                new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), 1)), Ui.lp(this, 0, 1, 0, 0, 8, 0));
        io.addView(Ui.button(this, "Exportar .srm", Ui.MIST, Ui.BLUE, v -> startActivityForResult(
                new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/octet-stream").putExtra(Intent.EXTRA_TITLE, id + ".srm"), 2)), Ui.lp(this, 0, 1, 0, 0, 0, 0));
        c.addView(io);
        c.addView(Ui.button(this, "Reiniciar o jogo", Ui.PAPER, Ui.CORAL, v -> new AlertDialog.Builder(this).setTitle("Reiniciar o jogo?")
                .setMessage("Ele volta para a tela de abertura. O que você não salvou será perdido.")
                .setNegativeButton("Cancelar", null).setPositiveButton("Reiniciar", (d, w) -> { Native.reset(); closeMenu(); }).show()), Ui.lp(this, -1, 0, 0, 10, 0, 0));

        ScrollView sv = new ScrollView(this);
        sv.addView(c);
        int w = Math.min(root.getWidth() - Ui.dp(this, 32), Ui.dp(this, 460));
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(w, -2, Gravity.CENTER);
        lp.topMargin = lp.bottomMargin = Ui.dp(this, 14);
        shade.addView(sv, lp);
        boolean again = menu != null;
        menu = shade;
        root.addView(shade);
        if (!again) { sv.setScaleX(.94f); sv.setScaleY(.94f); sv.setAlpha(0); sv.animate().scaleX(1).scaleY(1).alpha(1).setDuration(160).start(); }
        go.requestFocus();
    }
    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    @Override protected void onActivityResult(int q, int r, Intent d) {
        if (r != RESULT_OK || d == null || d.getData() == null || !started) return;
        Uri u = d.getData();
        try {
            if (q == 1) {
                if (!Library.displayName(getContentResolver(), u).toLowerCase(java.util.Locale.ROOT).endsWith(".srm")) { toast("Escolha um arquivo .srm"); return; }
                byte[] data;
                try (InputStream in = getContentResolver().openInputStream(u)) { data = Library.read(in, 1 << 20); }
                File t = new File(getCacheDir(), "import.srm");
                try (OutputStream o = new FileOutputStream(t)) { o.write(data); }
                if (Native.importSram(t.getPath())) { toast("Progresso importado"); if (menu != null) closeMenu(); } else toast("Não consegui importar");
            } else {
                Native.flush();
                File s = Library.sram(this, id);
                if (!s.exists()) { toast("Este jogo ainda não tem progresso salvo"); return; }
                try (InputStream in = new FileInputStream(s); OutputStream o = getContentResolver().openOutputStream(u)) { o.write(Library.read(in, 1 << 20)); }
                toast("Progresso exportado");
            }
        } catch (IOException | SecurityException e) { toast("Não consegui abrir o arquivo"); }
    }
}
