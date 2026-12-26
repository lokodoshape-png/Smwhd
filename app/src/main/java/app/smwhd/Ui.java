package app.smwhd;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

final class Ui {
    static final int INK = 0xFF16304F, SOFT = 0xFF5A7391, BLUE = 0xFF0B6BCB, AQUA = 0xFF12B5A6, CORAL = 0xFFE4572E, PAPER = 0xFFFFFFFF, MIST = 0xFFE6F2FC;

    static int dp(Context c, float v) { return Math.round(v * c.getResources().getDisplayMetrics().density); }

    static GradientDrawable box(Context c, int color, float r) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color); g.setCornerRadius(dp(c, r));
        return g;
    }
    static TextView text(Context c, String s, float sp, int color, boolean bold) {
        TextView t = new TextView(c);
        t.setText(s); t.setTextSize(sp); t.setTextColor(color);
        t.setTypeface(Typeface.create(bold ? "sans-serif-medium" : "sans-serif", bold ? Typeface.BOLD : Typeface.NORMAL));
        return t;
    }
    static TextView button(Context c, String s, int bg, int fg, View.OnClickListener l) {
        TextView t = text(c, s, 15, fg, true);
        t.setGravity(Gravity.CENTER);
        t.setMinHeight(dp(c, 48));
        t.setPadding(dp(c, 16), dp(c, 10), dp(c, 16), dp(c, 10));
        t.setBackground(new RippleDrawable(ColorStateList.valueOf(0x33000000), box(c, bg, 14), null));
        t.setClickable(true); t.setFocusable(true); t.setOnClickListener(l);
        t.setOnFocusChangeListener((v, f) -> v.setAlpha(f ? 0.8f : 1f));
        return t;
    }
    static LinearLayout.LayoutParams lp(Context c, int w, float weight, int l, int t, int r, int b) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(w, -2, weight);
        p.setMargins(dp(c, l), dp(c, t), dp(c, r), dp(c, b));
        return p;
    }
}
