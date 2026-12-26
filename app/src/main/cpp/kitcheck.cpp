// uso: kitcheck extrair rom pasta | montar rom pasta bps rom2 | criar a b bps
#include "kit.h"
#include <cstdio>
int main(int c, char** v) {
    std::string m = c > 1 ? v[1] : "", e = "uso incorreto", r;
    if (m == "extrair" && c == 4) e = kitExtract(v[2], v[3]); if (m == "montar" && c == 6) e = kitBuild(v[2], v[3], v[4], v[5], r); if (m == "criar" && c == 5) e = kitCreateBps(v[2], v[3], v[4]);
    puts(e.empty() ? ("ok " + r).c_str() : e.c_str()); return !e.empty();
}
