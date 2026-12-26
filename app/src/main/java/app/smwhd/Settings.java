package app.smwhd;

import android.content.Context;
import android.content.SharedPreferences;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Opcoes usadas tanto no menu inicial quanto no menu do jogo. */
final class Settings {
    private static final int[] SCALES = {4, 6, 1};
    private static final String[] SCALE_NAMES = {"HD 4x", "Ultra HD 6x", "Original"};

    static void image(Context x, LinearLayout c, SharedPreferences prefs, Runnable ok) {
        title(x, c, "Imagem");
        int cur = 0;
        for (int i = 0; i < SCALES.length; i++) if (SCALES[i] == prefs.getInt("scale", 4)) cur = i;
        choice(x, c, SCALE_NAMES, cur, i -> { prefs.edit().putInt("scale", SCALES[i]).apply(); ok.run(); });
        choice(x, c, new String[]{"Limpo", "Com pontilhado"}, prefs.getBoolean("clean", true) ? 0 : 1, i -> { prefs.edit().putBoolean("clean", i == 0).apply(); ok.run(); });
        choice(x, c, new String[]{"Tela cheia", "Comparar lado a lado"}, prefs.getBoolean("compare", false) ? 1 : 0, i -> { prefs.edit().putBoolean("compare", i == 1).apply(); ok.run(); });
        choice(x, c, new String[]{"Proporção da TV", "Pixels quadrados"}, prefs.getInt("aspect", 0), i -> { prefs.edit().putInt("aspect", i).apply(); ok.run(); });
    }
    static void buttons(Context x, LinearLayout c, SharedPreferences prefs, Runnable ok) {
        title(x, c, "Botões na tela");
        float al = prefs.getFloat("alpha", .55f);
        choice(x, c, new String[]{"Discretos", "Médios", "Fortes"}, al < .4f ? 0 : al < .7f ? 1 : 2, i -> {
            prefs.edit().putFloat("alpha", new float[]{.28f, .55f, .85f}[i]).apply(); ok.run();
        });
    }
    static void title(Context x, LinearLayout c, String s) { c.addView(Ui.text(x, s, 16, Ui.INK, true), Ui.lp(x, -2, 0, 0, 14, 0, 8)); }

    interface Pick { void on(int i); }
    static void choice(Context x, LinearLayout c, String[] names, int sel, Pick cb) {
        LinearLayout r = new LinearLayout(x);
        TextView[] v = new TextView[names.length];
        for (int i = 0; i < names.length; i++) {
            final int k = i;
            v[i] = Ui.button(x, names[i], 0, 0, w -> { cb.on(k); paint(x, v, k); });
            v[i].setTextSize(14);
            v[i].setPadding(Ui.dp(x, 6), 0, Ui.dp(x, 6), 0);
            LinearLayout.LayoutParams p = Ui.lp(x, 0, 1, 0, 0, i < names.length - 1 ? 6 : 0, 6);
            p.height = -1;
            r.addView(v[i], p);
        }
        paint(x, v, sel);
        c.addView(r);
    }
    private static void paint(Context x, TextView[] v, int sel) {
        for (int i = 0; i < v.length; i++) {
            v[i].setBackground(Ui.box(x, i == sel ? Ui.BLUE : Ui.MIST, 12));
            v[i].setTextColor(i == sel ? 0xFFFFFFFF : Ui.BLUE);
            v[i].setSelected(i == sel);
        }
    }
}
