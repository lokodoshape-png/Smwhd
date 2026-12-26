// uso: bpscheck original patch.bps saida
#include "bps.h"
#include <cstdio>
int main(int c, char** v) { if (c < 4) return 2; auto e = bpsApplyFile(v[1], v[2], v[3]); puts(e.empty() ? "ok" : e.c_str()); return !e.empty(); }
