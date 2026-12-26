package app.smwhd;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.view.HapticFeedbackConstants;
import android.view.MotionEvent;
import android.view.View;

/** Controle na tela. Aceita varios dedos e deslizar de um botao para outro. */
final class PadView extends View {
    interface Listener { void onPad(int mask); void onMenu(); }
    private static final class Btn {
        final String label; final int bit, color; float x, y, w, h;
        Btn(String l, int b, int c) { label = l; bit = b; color = c; }
    }
    private final Btn a = new Btn("A", Native.A, 0xE4572E), b = new Btn("B", Native.B, 0xF2B134), x = new Btn("X", Native.X, 0x2F7DD1), y = new Btn("Y", Native.Y, 0x2E9E6B),
            l = new Btn("L", Native.L, 0x8FA3B8), r = new Btn("R", Native.R, 0x8FA3B8), sel = new Btn("Select", Native.SELECT, 0x8FA3B8), st = new Btn("Start", Native.START, 0x8FA3B8);
    private final Btn[] all = {a, b, x, y, l, r, sel, st};
    private final RectF menu = new RectF();
    private float dx, dy, dr;
    private int mask;
    float alpha = .55f, size = 1f;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Listener listener;

    PadView(Context c, Listener li) {
        super(c); listener = li;
        p.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD)); p.setTextAlign(Paint.Align.CENTER);
    }
    private void put(Btn k, float cx, float cy, float w, float h) { k.x = cx; k.y = cy; k.w = w; k.h = h; }

    void layoutPad() {
        float W = getWidth(), H = getHeight(), d = getResources().getDisplayMetrics().density;
        if (W == 0) return;
        boolean land = W > H;
        float u = Math.min((land ? H : W) / 360f, d * 1.35f) * size;
        float m = 14 * u;
        dr = 66 * u;
        float base = land ? H - 24 * u : H - 96 * u;
        dx = m + dr + (land ? 10 * u : 0); dy = base - dr;
        float bw = 29 * u, off = 41 * u, cx = W - m - off - bw - (land ? 10 * u : 0), cy = base - off - bw;
        put(a, cx + off, cy, bw, bw); put(b, cx, cy + off, bw, bw); put(x, cx, cy - off, bw, bw); put(y, cx - off, cy, bw, bw);
        float ly = land ? 34 * u : Math.min(dy, cy) - dr - 52 * u;
        put(l, m + 42 * u, ly, 40 * u, 20 * u); put(r, W - m - 42 * u, ly, 40 * u, 20 * u);
        float sy = land ? H - 24 * u : H - 44 * u;
        put(sel, W / 2 - 40 * u, sy, 34 * u, 15 * u); put(st, W / 2 + 40 * u, sy, 34 * u, 15 * u);
        float mh = 17 * u, my = land ? 24 * u : ly;
        menu.set(W / 2 - 34 * u, my - mh, W / 2 + 34 * u, my + mh);
        invalidate();
    }
    @Override protected void onSizeChanged(int w, int h, int ow, int oh) { layoutPad(); }

    @Override protected void onDraw(Canvas c) {
        int al = (int) (alpha * 255);
        for (Btn k : all) {
            boolean on = (mask & k.bit) != 0;
            p.setColor((on ? 0xFFFFFF : k.color) | al << 24);
            c.drawRoundRect(k.x - k.w, k.y - k.h, k.x + k.w, k.y + k.h, k.h, k.h, p);
            text(c, k.label, k.x, k.y, k.h * (k.label.length() > 1 ? .85f : .95f), on ? 0x16304F : 0xFFFFFF, al);
        }
        p.setColor(0x8FA3B8 | (al / 2) << 24);
        c.drawCircle(dx, dy, dr, p);
        float t = dr * .30f, len = dr * .88f;
        for (int i = 0; i < 4; i++) {
            int bit = new int[]{Native.UP, Native.RIGHT, Native.DOWN, Native.LEFT}[i];
            p.setColor(((mask & bit) != 0 ? 0xFFFFFF : 0xD6E2EE) | ((mask & bit) != 0 ? 255 : al) << 24);
            c.save(); c.rotate(90 * i, dx, dy);
            c.drawRoundRect(dx - t, dy - len, dx + t, dy - t, t * .4f, t * .4f, p);
            c.restore();
        }
        p.setColor(0x16304F | al << 24);
        c.drawRoundRect(menu, menu.height() / 2, menu.height() / 2, p);
        text(c, "Menu", menu.centerX(), menu.centerY(), menu.height() * .45f, 0xFFFFFF, Math.max(al, 200));
    }
    private void text(Canvas c, String s, float cx, float cy, float sz, int color, int al) {
        p.setTextSize(sz); p.setColor(color | Math.min(255, al + 70) << 24);
        c.drawText(s, cx, cy - (p.ascent() + p.descent()) / 2, p);
    }
    @Override public boolean onTouchEvent(MotionEvent e) {
        int act = e.getActionMasked(), up = act == MotionEvent.ACTION_POINTER_UP ? e.getActionIndex() : -1, m = 0;
        if (act == MotionEvent.ACTION_DOWN && menu.contains(e.getX(), e.getY())) { listener.onMenu(); return false; }
        if (act != MotionEvent.ACTION_UP && act != MotionEvent.ACTION_CANCEL)
            for (int i = 0; i < e.getPointerCount(); i++) if (i != up) m |= hit(e.getX(i), e.getY(i));
        if (m != mask) {
            if ((m & ~mask) != 0) performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP);
            mask = m; listener.onPad(m); invalidate();
        }
        return true;
    }
    private int hit(float px, float py) {
        float ex = px - dx, ey = py - dy, dist = (float) Math.hypot(ex, ey);
        if (dist < dr * 1.45f) {
            if (dist < dr * .18f) return 0;
            int o = (int) Math.round(Math.atan2(ey, ex) / (Math.PI / 4)) & 7; // 0=direita, no sentido horario
            return new int[]{Native.RIGHT, Native.RIGHT | Native.DOWN, Native.DOWN, Native.DOWN | Native.LEFT, Native.LEFT, Native.LEFT | Native.UP, Native.UP, Native.UP | Native.RIGHT}[o];
        }
        int m = 0;
        for (Btn k : all) {
            boolean face = k.w == k.h;
            // Area maior que o desenho: encostar entre dois botoes aperta os dois (correr e pular).
            float g = face ? 1.22f : 1.3f;
            if (face ? Math.hypot(px - k.x, py - k.y) < k.w * g : Math.abs(px - k.x) < k.w * g && Math.abs(py - k.y) < k.h * 1.6f) m |= k.bit;
        }
        return m;
    }
}
