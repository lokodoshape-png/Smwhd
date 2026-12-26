package app.smwhd;

import android.content.ContentResolver;
import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.provider.OpenableColumns;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.util.zip.ZipOutputStream;

/** Jogos do usuario, guardados so na area privada do app. */
final class Library {
    private static final int MAX = 16 << 20;

    static File roms(Context c) { return dir(c, "roms"); }
    static File saves(Context c) { return dir(c, "saves"); }
    private static File dir(Context c, String n) { File f = new File(c.getFilesDir(), n); f.mkdirs(); return f; }

    static File sram(Context c, String id) { return new File(saves(c), id + ".srm"); }
    static File state(Context c, String id, String slot) { return new File(saves(c), id + "." + slot + ".state"); }

    static List<File> list(Context c) {
        List<File> r = new ArrayList<>();
        File[] a = roms(c).listFiles();
        if (a != null) for (File f : a) if (f.getName().endsWith(".sfc")) r.add(f);
        Collections.sort(r, (x, y) -> Long.compare(y.lastModified(), x.lastModified()));
        return r;
    }
    static String id(File rom) { String n = rom.getName(); return n.substring(0, n.length() - 4); }

    static void delete(Context c, String id) {
        new File(roms(c), id + ".sfc").delete();
        sram(c, id).delete();
        bps(c, id).delete();
        for (String s : new String[]{"auto", "1", "2", "3"}) state(c, id, s).delete();
    }

    static byte[] read(InputStream in, int max) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] b = new byte[65536];
        for (int n; (n = in.read(b)) > 0; ) {
            o.write(b, 0, n);
            if (o.size() > max) throw new IOException("O arquivo é grande demais para um jogo de SNES.");
        }
        return o.toByteArray();
    }

    static String displayName(ContentResolver r, Uri u) {
        try (Cursor q = r.query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (q != null && q.moveToFirst() && q.getString(0) != null) return q.getString(0);
        } catch (RuntimeException ignored) { }
        String s = u.getLastPathSegment();
        return s == null ? "jogo.sfc" : s.substring(s.lastIndexOf('/') + 1);
    }

    private static boolean isRom(String n) {
        n = n.toLowerCase(Locale.ROOT);
        return n.endsWith(".sfc") || n.endsWith(".smc") || n.endsWith(".fig") || n.endsWith(".swc");
    }

    /** Aplica o patch numa copia; o jogo original continua na lista. */
    static void patch(Context c, String id, Uri u) throws IOException {
        String n = displayName(c.getContentResolver(), u);
        n = n.replaceAll("(?i)\\.bps$", "").replaceAll("[^\\p{L}\\p{N} ._()\\-]", "").trim();
        String name = id + " - " + (n.isEmpty() ? "modificado" : n);
        if (name.length() > 80) name = name.substring(0, 80);
        File t = new File(c.getCacheDir(), "patch.bps");
        try (InputStream in = c.getContentResolver().openInputStream(u); OutputStream o = new FileOutputStream(t)) {
            if (in == null) throw new IOException("Não consegui abrir o arquivo.");
            o.write(read(in, MAX));
        }
        String err = Native.bps(new File(roms(c), id + ".sfc").getPath(), t.getPath(), new File(roms(c), name + ".sfc").getPath());
        t.delete();
        if (!err.isEmpty()) throw new IOException(err);
    }

    static File bps(Context c, String id) { return new File(saves(c), id + ".bps"); }

    /** Demonstracao propria, colocada na lista so na primeira vez. */
    static void demo(Context c) {
        android.content.SharedPreferences p = c.getSharedPreferences("app", Context.MODE_PRIVATE);
        if (p.getBoolean("demo", false)) return;
        try (InputStream in = c.getAssets().open("tuim.sfc"); OutputStream o = new FileOutputStream(new File(roms(c), "Tuim - demonstração.sfc"))) {
            o.write(read(in, MAX));
            p.edit().putBoolean("demo", true).apply();
        } catch (IOException ignored) { }
    }
    private static File cleanDir(Context c) {
        File d = new File(c.getCacheDir(), "kit");
        d.mkdirs();
        File[] a = d.listFiles();
        if (a != null) for (File f : a) f.delete();
        return d;
    }
    /** Grava num ZIP os PNGs extraidos do jogo. */
    static void exportGraphics(Context c, String id, Uri u) throws IOException {
        File d = cleanDir(c);
        String err = Native.kitExtract(new File(roms(c), id + ".sfc").getPath(), d.getPath());
        if (!err.isEmpty()) {
            try { android.provider.DocumentsContract.deleteDocument(c.getContentResolver(), u); } catch (Exception ignored) { }
            throw new IOException(err);
        }
        try (ZipOutputStream z = new ZipOutputStream(c.getContentResolver().openOutputStream(u))) {
            File[] a = d.listFiles();
            if (a != null) for (File f : a) {
                z.putNextEntry(new ZipEntry(f.getName()));
                try (InputStream in = new java.io.FileInputStream(f)) { z.write(read(in, MAX)); }
                z.closeEntry();
            }
        }
    }
    /** Le o ZIP editado, cria o jogo novo na lista e guarda o patch. */
    static void build(Context c, String id, Uri u) throws IOException {
        File d = cleanDir(c);
        int n = 0;
        try (InputStream in = c.getContentResolver().openInputStream(u)) {
            if (in == null) throw new IOException("Não consegui abrir o arquivo.");
            ZipInputStream z = new ZipInputStream(in);
            for (ZipEntry e; (e = z.getNextEntry()) != null; ) {
                String name = new File(e.getName()).getName();
                if (!name.matches("(?i)GFX[0-9A-F]{2}\\.png") && !name.equals("edicoes.txt") && !name.matches("\\$[0-9A-Fa-f]{6}[\\w\\-]*\\.bin")) continue;
                if (name.toLowerCase(Locale.ROOT).endsWith(".png")) name = name.substring(0, name.length() - 4).toUpperCase(Locale.ROOT) + ".png";
                if (++n > 300) break;
                try (OutputStream o = new FileOutputStream(new File(d, name))) { o.write(read(z, 4 << 20)); }
            }
        }
        if (n == 0) throw new IOException("Esse ZIP não tem os gráficos extraídos pelo app (GFX00.png, GFX01.png...).");
        String err = Native.kitBuild(new File(roms(c), id + ".sfc").getPath(), d.getPath(), bps(c, id).getPath(), new File(roms(c), id + " - minha edição.sfc").getPath());
        if (!err.isEmpty()) throw new IOException(err);
    }
    static void exportBps(Context c, String id, Uri u) throws IOException {
        try (InputStream in = new java.io.FileInputStream(bps(c, id)); OutputStream o = c.getContentResolver().openOutputStream(u)) { o.write(read(in, MAX)); }
    }

    static File add(Context c, Uri u) throws IOException {
        String name = displayName(c.getContentResolver(), u);
        byte[] data = null;
        try (InputStream in = c.getContentResolver().openInputStream(u)) {
            if (in == null) throw new IOException("Não consegui abrir o arquivo.");
            if (name.toLowerCase(Locale.ROOT).endsWith(".zip")) {
                ZipInputStream z = new ZipInputStream(in);
                for (ZipEntry e; (e = z.getNextEntry()) != null; )
                    if (!e.isDirectory() && isRom(e.getName())) {
                        name = new File(e.getName()).getName();
                        data = read(z, MAX);
                        break;
                    }
                if (data == null) throw new IOException("Esse ZIP não tem um jogo de SNES (.sfc ou .smc) dentro.");
            } else data = read(in, MAX);
        }
        if (!isRom(name)) throw new IOException("Escolha um jogo de SNES: arquivo .sfc, .smc ou .zip.");
        if (data.length < 0x8000) throw new IOException("Esse arquivo é pequeno demais para ser um jogo de SNES.");
        String id = name.substring(0, name.lastIndexOf('.')).replaceAll("[^\\p{L}\\p{N} ._()\\-\\[\\]!]", "").trim();
        if (id.isEmpty()) id = "Jogo";
        if (id.length() > 80) id = id.substring(0, 80);
        File out = new File(roms(c), id + ".sfc"), tmp = new File(roms(c), id + ".tmp");
        try (OutputStream o = new FileOutputStream(tmp)) { o.write(data); }
        if (!tmp.renameTo(out)) throw new IOException("Não consegui guardar o jogo.");
        return out;
    }
}
