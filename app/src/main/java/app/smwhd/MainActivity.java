package app.smwhd;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.text.format.DateUtils;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.File;
import java.io.IOException;
import java.util.List;

public class MainActivity extends Activity {
    private LinearLayout list;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        Library.demo(this);
        FrameLayout root = new FrameLayout(this);
        root.addView(new SkyView(this));
        ScrollView sv = new ScrollView(this);
        sv.setClipToPadding(false);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.CENTER_HORIZONTAL);
        int m = Ui.dp(this, 20);
        col.setPadding(m, m, m, m);
        sv.addView(col);
        root.addView(sv);
        root.setOnApplyWindowInsetsListener((v, in) -> {
            sv.setPadding(in.getSystemWindowInsetLeft(), in.getSystemWindowInsetTop(), in.getSystemWindowInsetRight(), in.getSystemWindowInsetBottom());
            return in;
        });
        root.setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);

        ImageView logo = new ImageView(this);
        logo.setImageResource(R.drawable.logo);
        col.addView(logo, new LinearLayout.LayoutParams(Ui.dp(this, 112), Ui.dp(this, 112)));
        logo.setScaleX(.6f); logo.setScaleY(.6f); logo.setAlpha(0f);
        logo.animate().scaleX(1).scaleY(1).alpha(1).setDuration(500).setInterpolator(new android.view.animation.OvershootInterpolator()).start();
        col.addView(Ui.text(this, "SMWHD", 34, 0xFFFFFFFF, true), Ui.lp(this, -2, 0, 0, 8, 0, 0));
        TextView sub = Ui.text(this, "Seus jogos de SNES em alta definição", 16, Ui.INK, false);
        sub.setGravity(Gravity.CENTER);
        col.addView(sub, Ui.lp(this, -2, 0, 0, 2, 0, 18));

        int w = Math.min(getResources().getDisplayMetrics().widthPixels - 2 * m, Ui.dp(this, 520));
        col.addView(Ui.button(this, "Adicionar jogo", Ui.CORAL, 0xFFFFFFFF, v -> pick()), Ui.lp(this, w, 0, 0, 0, 0, 16));
        LinearLayout nav = new LinearLayout(this);
        nav.addView(Ui.button(this, "Ajustes", Ui.PAPER, Ui.BLUE, v -> settings()), Ui.lp(this, 0, 1, 0, 0, 8, 0));
        nav.addView(Ui.button(this, "Como jogar", Ui.PAPER, Ui.BLUE, v -> info("Como jogar", HELP)), Ui.lp(this, 0, 1.3f, 0, 0, 8, 0));
        nav.addView(Ui.button(this, "Sobre", Ui.PAPER, Ui.BLUE, v -> info("Sobre", ABOUT)), Ui.lp(this, 0, 1, 0, 0, 0, 0));
        col.addView(nav, Ui.lp(this, w, 0, 0, 0, 0, 18));
        TextView mine = Ui.text(this, "Meus jogos", 20, Ui.INK, true);
        col.addView(mine, Ui.lp(this, w, 0, 0, 0, 0, 8));
        list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        col.addView(list, new LinearLayout.LayoutParams(w, -2));
        setContentView(root);
        if (b == null) open(getIntent()); else patchId = b.getString("patch");
    }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); open(i); }
    @Override protected void onResume() { super.onResume(); refresh(); }

    private void open(Intent i) { if (i != null && Intent.ACTION_VIEW.equals(i.getAction()) && i.getData() != null) add(i.getData()); }

    private void refresh() {
        list.removeAllViews();
        List<File> roms = Library.list(this);
        if (roms.isEmpty()) {
            TextView t = Ui.text(this, "Toque em \"Adicionar jogo\" e escolha o arquivo do seu jogo (.sfc, .smc ou .zip).\n\nEle fica guardado só neste aparelho e aparece aqui, pronto para jogar.", 16, Ui.INK, false);
            t.setBackground(Ui.box(this, Ui.PAPER, 20));
            int p = Ui.dp(this, 20);
            t.setPadding(p, p, p, p);
            list.addView(t);
        }
        for (File f : roms) list.addView(card(f), Ui.lp(this, -1, 0, 0, 0, 0, 12));
    }

    private View card(File rom) {
        String id = Library.id(rom);
        File auto = Library.state(this, id, "auto");
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setBackground(Ui.box(this, Ui.PAPER, 20));
        c.setElevation(Ui.dp(this, 3));
        int p = Ui.dp(this, 16);
        c.setPadding(p, p, p, p);
        c.addView(Ui.text(this, id, 18, Ui.INK, true));
        String when = auto.exists() ? "Jogado " + DateUtils.getRelativeTimeSpanString(auto.lastModified(), System.currentTimeMillis(), 0) : "Ainda não jogado";
        c.addView(Ui.text(this, when, 14, Ui.SOFT, false), Ui.lp(this, -2, 0, 0, 2, 0, 12));
        LinearLayout row = new LinearLayout(this);
        if (auto.exists()) {
            row.addView(Ui.button(this, "Continuar", Ui.BLUE, 0xFFFFFFFF, v -> play(id, true)), Ui.lp(this, 0, 1, 0, 0, 8, 0));
            row.addView(Ui.button(this, "Do início", Ui.MIST, Ui.BLUE, v -> play(id, false)), Ui.lp(this, 0, 1, 0, 0, 8, 0));
        } else row.addView(Ui.button(this, "Jogar", Ui.BLUE, 0xFFFFFFFF, v -> play(id, false)), Ui.lp(this, 0, 1, 0, 0, 8, 0));
        row.addView(Ui.button(this, "Excluir", Ui.PAPER, Ui.SOFT, v -> new AlertDialog.Builder(this)
                .setTitle("Excluir este jogo?")
                .setMessage(id + "\n\nO jogo e o progresso salvo no app serão apagados. O arquivo original que você escolheu não é afetado.")
                .setNegativeButton("Cancelar", null)
                .setPositiveButton("Excluir", (d, x) -> { Library.delete(this, id); refresh(); }).show()));
        c.addView(row);
        LinearLayout tools = new LinearLayout(this);
        tools.addView(Ui.button(this, "Aplicar patch", Ui.PAPER, Ui.BLUE, v -> { patchId = id; choose(2); }), Ui.lp(this, 0, 1, 0, 0, 8, 0));
        tools.addView(Ui.button(this, "Criar patch", Ui.PAPER, Ui.BLUE, v -> create(id)), Ui.lp(this, 0, 1, 0, 0, 0, 0));
        c.addView(tools, Ui.lp(this, -1, 0, 0, 6, 0, 0));
        return c;
    }
    private void play(String id, boolean resume) {
        new File(Library.roms(this), id + ".sfc").setLastModified(System.currentTimeMillis());
        startActivity(new Intent(this, GameActivity.class).putExtra("id", id).putExtra("resume", resume));
    }
    private static final String HELP = "1. Toque em \"Adicionar jogo\" e escolha o seu arquivo .sfc, .smc ou .zip.\n\n2. Toque em \"Jogar\". Use os botões na tela ou conecte um controle Bluetooth.\n\n3. Dentro do jogo, \"Menu\" abre os três espaços para salvar, a imagem e a velocidade.\n\nO jogo salva sozinho ao sair. \"Continuar\" volta de onde você parou.\n\nPatch: \"Aplicar patch\" cria uma cópia modificada com um arquivo .bps. \"Criar patch\" extrai os gráficos para você editar e gera o seu .bps. O jogo original nunca muda.";
    private static final String ABOUT = "SMWHD 1.1\n\nRoda jogos de SNES e amplia a imagem em tempo real, com cenário e personagens tratados separadamente.\n\nNenhum jogo vem incluído: use o arquivo do jogo que você possui.\n\nBaseado no Snes9x (uso não comercial). Ampliação xBRZ, de Zenju (GPLv3). Este app não é ligado à Nintendo.";
    private String patchId;

    private void info(String title, String text) { new AlertDialog.Builder(this).setTitle(title).setMessage(text).setPositiveButton("Entendi", null).show(); }
    private void create(String id) {
        patchId = id;
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        int p = Ui.dp(this, 20);
        c.setPadding(p, Ui.dp(this, 8), p, 0);
        AlertDialog d = new AlertDialog.Builder(this).setTitle("Criar patch").setNegativeButton("Fechar", null).create();
        c.addView(Ui.text(this, "Salve os gráficos, edite os PNGs sem mudar o tamanho nem o modo indexado, e traga o ZIP de volta. O jogo original não muda.", 15, Ui.SOFT, false), Ui.lp(this, -1, 0, 0, 0, 0, 14));
        c.addView(Ui.button(this, "1. Salvar gráficos em ZIP", Ui.BLUE, 0xFFFFFFFF, v -> { d.dismiss(); save(3, "application/zip", id + " - graficos.zip"); }), Ui.lp(this, -1, 0, 0, 0, 0, 8));
        c.addView(Ui.button(this, "2. Montar com o ZIP editado", Ui.CORAL, 0xFFFFFFFF, v -> { d.dismiss(); choose(4); }), Ui.lp(this, -1, 0, 0, 0, 0, 8));
        TextView b = Ui.button(this, "3. Salvar o patch .bps", Ui.MIST, Ui.BLUE, v -> { d.dismiss(); save(5, "application/octet-stream", id + ".bps"); });
        boolean has = Library.bps(this, id).exists();
        b.setEnabled(has);
        if (!has) b.setAlpha(.4f);
        c.addView(b, Ui.lp(this, -1, 0, 0, 0, 0, 0));
        d.setView(c);
        d.show();
    }
    private void save(int code, String type, String name) {
        startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(type).putExtra(Intent.EXTRA_TITLE, name), code);
    }
    private void settings() {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        int p = Ui.dp(this, 20);
        c.setPadding(p, 0, p, 0);
        android.content.SharedPreferences prefs = getSharedPreferences("video", MODE_PRIVATE);
        Settings.image(this, c, prefs, () -> { });
        Settings.buttons(this, c, prefs, () -> { });
        ScrollView s = new ScrollView(this);
        s.addView(c);
        new AlertDialog.Builder(this).setTitle("Ajustes").setView(s).setPositiveButton("Pronto", null).show();
    }
    @Override protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); b.putString("patch", patchId); }
    private void pick() { choose(1); }
    private void choose(int code) {
        startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), code);
    }
    @Override protected void onActivityResult(int q, int r, Intent d) { if (r != RESULT_OK || d == null || d.getData() == null) return; Uri u = d.getData(); String id = patchId; if (q == 1) add(u);
        else if (id == null) return;
        else if (q == 2) work(() -> Library.patch(this, id, u), "Não deu para aplicar", "Patch aplicado. O jogo modificado está na lista, junto do original.");
        else if (q == 3) work(() -> Library.exportGraphics(this, id, u), "Não deu para extrair", "Gráficos salvos. Agora edite os PNGs do ZIP.");
        else if (q == 4) work(() -> Library.build(this, id, u), "Não deu para montar", "Pronto! O jogo editado está na lista. Para guardar o patch, abra \"Criar patch\" de novo e use o passo 3.");
        else if (q == 5) work(() -> Library.exportBps(this, id, u), "Não deu para salvar", "Patch salvo.");
    }

    private interface Job { void run() throws IOException; }
    private void add(Uri u) { work(() -> Library.add(this, u), "Não deu para adicionar", null); }
    private void work(Job job, String failTitle, String done) {
        new Thread(() -> {
            String err = null;
            try { job.run(); }
            catch (IOException e) { err = e.getMessage(); }
            catch (SecurityException e) { err = "O Android não deixou abrir esse arquivo. Tente pelo botão \"Adicionar jogo\"."; }
            final String msg = err;
            runOnUiThread(() -> {
                if (isDestroyed()) return;
                refresh();
                if (msg == null && done != null) info("Tudo certo", done);
                if (msg != null) new AlertDialog.Builder(this).setTitle(failTitle).setMessage(msg).setPositiveButton("Entendi", null).show();
            });
        }).start();
    }
}
