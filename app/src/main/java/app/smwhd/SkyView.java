package app.smwhd;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Shader;
import android.os.SystemClock;
import android.view.View;

/** Fundo da tela inicial: circulos em pixels a esquerda que ficam lisos a direita (a ideia do app). */
final class SkyView extends View {
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private Shader bg;
    private static final float[][] DOTS = {{.12f, .10f, 46, .5f}, {.86f, .16f, 62, .35f}, {.30f, .42f, 34, .7f}, {.93f, .58f, 40, .6f}, {.08f, .78f, 58, .4f}, {.66f, .90f, 48, .5f}};
    private static final int[] COLORS = {0x33FFFFFF, 0x40FFFFFF, 0x33FFD166, 0x33FFFFFF, 0x33FF9F80, 0x40FFFFFF};

    SkyView(Context c) { super(c); }
    @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
        bg = new LinearGradient(0, 0, w * .4f, h, new int[]{0xFF2F9BF0, 0xFF7CCBF7, 0xFFD8F1EC}, null, Shader.TileMode.CLAMP);
    }
    @Override protected void onDraw(Canvas c) {
        p.setShader(bg); c.drawRect(0, 0, getWidth(), getHeight(), p); p.setShader(null);
        float t = SystemClock.uptimeMillis() / 1000f, d = getResources().getDisplayMetrics().density;
        for (int i = 0; i < DOTS.length; i++) {
            float[] o = DOTS[i];
            float cx = o[0] * getWidth(), cy = o[1] * getHeight() + (float) Math.sin(t * o[3] + i) * 12 * d, r = o[2] * d;
            p.setColor(COLORS[i]);
            c.save(); c.clipRect(cx, cy - r * 2, cx + r * 2, cy + r * 2); c.drawCircle(cx, cy, r, p); c.restore();
            float s = r / 5;
            for (int y = -5; y < 5; y++) {
                int n = (int) Math.round(Math.sqrt(25 - (y + .5) * (y + .5)));
                c.drawRect(cx - n * s, cy + y * s, cx, cy + (y + 1) * s, p);
            }
        }
        postInvalidateDelayed(33);
    }
}
