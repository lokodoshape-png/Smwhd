#include "bps.h"
#include "emu.h"
#include <cstring>

uint32_t crc32Of(const uint8_t* d, size_t n) {
    static const std::vector<uint32_t> t = [] { std::vector<uint32_t> v(256); for (uint32_t i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = c >> 1 ^ (c & 1 ? 0xEDB88320u : 0); v[i] = c; } return v; }();
    uint32_t c = ~0u;
    while (n--) c = c >> 8 ^ t[(c ^ *d++) & 255];
    return ~c;
}
static uint32_t le(const uint8_t* p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }

std::string bpsApply(std::vector<uint8_t> src, const std::vector<uint8_t>& p, std::vector<uint8_t>& out) {
    const char* bad = "O arquivo de patch está danificado ou não é um BPS.";
    if (p.size() < 19 || memcmp(p.data(), "BPS1", 4)) return bad;
    const size_t end = p.size() - 12;
    if (crc32Of(p.data(), p.size() - 4) != le(&p[end + 8])) return bad;
    size_t i = 4; bool ok = true;
    auto num = [&]() -> uint64_t {
        uint64_t v = 0, sh = 1;
        for (int k = 0; k < 9; k++) {
            if (i >= end) break;
            uint8_t x = p[i++]; v += (uint64_t)(x & 0x7f) * sh;
            if (x & 0x80) return v;
            sh <<= 7; v += sh;
        }
        ok = false; return 0;
    };
    const uint64_t ss = num(), ts = num(), meta = num();
    if (!ok || ts > (32u << 20) || ts == 0 || meta > end - i) return bad;
    i += (size_t)meta;
    if (src.size() == ss + 512) src.erase(src.begin(), src.begin() + 512);   // cabecalho de copiador (.smc)
    if (src.size() != ss || crc32Of(src.data(), src.size()) != le(&p[end]))
        return "Este patch foi feito para outra versão do jogo. Ele não combina com o arquivo escolhido.";
    std::vector<uint8_t> t; t.reserve((size_t)ts);
    int64_t so = 0, to = 0;
    while (i < end) {
        uint64_t v = num(); uint64_t n = (v >> 2) + 1;
        if (!ok || n > ts - t.size()) return bad;
        switch (v & 3) {
            case 0: if (t.size() + n > src.size()) return bad; for (; n; n--) { uint8_t b = src[t.size()]; t.push_back(b); } break;
            case 1: if (n > end - i) return bad; t.insert(t.end(), p.begin() + i, p.begin() + i + (size_t)n); i += (size_t)n; break;
            default: {
                uint64_t o = num(); if (!ok || (o >> 1) > (64u << 20)) return bad;
                int64_t d = o & 1 ? -(int64_t)(o >> 1) : (int64_t)(o >> 1);
                if ((v & 3) == 2) { so += d; if (so < 0 || so + (int64_t)n > (int64_t)src.size()) return bad; for (; n; n--) t.push_back(src[(size_t)so++]); }
                else { to += d; if (to < 0 || to >= (int64_t)t.size()) return bad; for (; n; n--) { uint8_t b = t[(size_t)to++]; t.push_back(b); } }
            }
        }
    }
    if (t.size() != ts || crc32Of(t.data(), t.size()) != le(&p[end + 4])) return bad;
    out.swap(t);
    return "";
}
std::string bpsApplyFile(const std::string& s, const std::string& p, const std::string& o) {
    std::vector<uint8_t> a, b, c;
    if (!emu::readFile(s, a) || !emu::readFile(p, b)) return "Não consegui abrir o arquivo.";
    std::string e = bpsApply(a, b, c);
    if (e.empty() && !emu::writeFile(o, c.data(), c.size())) e = "Não consegui guardar o jogo modificado.";
    return e;
}
