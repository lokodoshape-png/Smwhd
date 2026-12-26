#!/usr/bin/env python3
"""Gera um conjunto ORIGINAL de sprites e cenario 4bpp para SNES e converte PNGs indexados.

  python gerar_graficos.py gerar [pasta]                     cria PNG, CHR, PAL, tilemap e mapa de VRAM/CGRAM
  python gerar_graficos.py converter arte.png [--bpp 4]      cria arte.chr, arte.pal e arte.map (tiles repetidos e
                                                             espelhados sao reaproveitados)
Requer: pip install pillow
"""
import argparse, json, math, sys
from pathlib import Path
from PIL import Image

# indice 0 = transparente (no fundo, a cor do ceu)
PAL_TUIM = ["000000", "2A1B4A", "4B2E83", "6F45B8", "9A6BE0", "C6A2F5", "B8860F", "F0B429", "FFE08A", "FFFFFF", "1A1030", "0E7C86", "2CC4C0", "A8F0E4", "D9534F", "FF9C8F"]
PAL_CRISTAL = ["000000", "3A1420", "7A2438", "B83B4E", "E8707A", "FFB3B0", "14495C", "1F7F98", "4FC3D9", "B4F1FA", "FFFFFF", "1A0A12", "5A4632", "8C7150", "C2A67C", "EBD9B4"]
PAL_CENARIO = ["2B2A5E", "1C1838", "35305F", "524A8A", "7A70B5", "A9A1DB", "7E3B2E", "C2603F", "F09A5C", "FFD08A", "0F5C63", "1F9490", "63D2B4", "3B3A78", "5450A0", "F6F3FF"]

def pal_bgr555(cores):
    o = bytearray()
    for c in cores:
        r, g, b = (round(int(c[k:k + 2], 16) * 31 / 255) for k in (0, 2, 4))
        o += (b << 10 | g << 5 | r).to_bytes(2, "little")
    return bytes(o)

def chr_tile(px, bpp):
    pl = [bytes(sum((px[y * 8 + x] >> k & 1) << 7 - x for x in range(8)) for y in range(8)) for k in range(bpp)]
    o = bytearray()
    for k in range(0, bpp, 2):
        for y in range(8): o += bytes([pl[k][y], pl[k + 1][y]])
    return bytes(o)

def tiles_de(im):
    return [im.crop((x, y, x + 8, y + 8)).tobytes() for y in range(0, im.height, 8) for x in range(0, im.width, 8)]

class Tela:
    def __init__(self, w, h, fundo=0): self.w, self.h, self.p = w, h, bytearray([fundo]) * (w * h)
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.p[y * self.w + x] = c
    def get(self, x, y): return self.p[y * self.w + x] if 0 <= x < self.w and 0 <= y < self.h else 0
    def elipse(self, cx, cy, rx, ry, rampa, ang=0):
        """rampa: do tom mais escuro ao mais claro; luz vinda do alto, a esquerda."""
        s, c = math.sin(ang), math.cos(ang)
        for y in range(self.h):
            for x in range(self.w):
                dx, dy = x + .5 - cx, y + .5 - cy
                u, v = (dx * c + dy * s) / rx, (dy * c - dx * s) / ry
                d = u * u + v * v
                if d <= 1:
                    luz = (math.sqrt(1 - d) * .55 - (dx / max(rx, ry)) * .35 - (dy / max(rx, ry)) * .5 + .45) / 1.25
                    self.set(x, y, rampa[max(0, min(len(rampa) - 1, int(luz * len(rampa))))])
    def poligono(self, pts, cor):
        for y in range(self.h):
            for x in range(self.w):
                px, py, dentro = x + .5, y + .5, False
                for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                    if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: dentro = not dentro
                if dentro: self.set(x, y, cor)
    def contorno(self, cor):
        n = bytearray(self.p)
        for y in range(self.h):
            for x in range(self.w):
                if not self.get(x, y) and any(self.get(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): n[y * self.w + x] = cor
        self.p = n
    def imagem(self): return Image.frombytes("P", (self.w, self.h), bytes(self.p))

def tuim(corpo=0, asa=0.0, pes=(0, 0), olho=True, inclina=0.0, cauda=0):
    """Tuim: passarinho roxo e redondo, de bico dourado e lenco turquesa."""
    t = Tela(32, 32); y = 17 + corpo
    t.poligono([(8, y), (1, y - 3 + cauda), (2, y + 1 + cauda), (0, y + 4 + cauda), (9, y + 6)], 2)
    t.poligono([(8, y + 1), (3, y - 1 + cauda), (9, y + 3)], 3)
    for x, d in ((13, pes[0]), (19, pes[1])):
        t.poligono([(x, 24), (x + 2, 24), (x + 2 + d, 29), (x + d, 29)], 6)
        t.poligono([(x - 1 + d, 28), (x + 5 + d, 28), (x + 5 + d, 30), (x - 1 + d, 30)], 7)
    t.elipse(16, y, 9.6, 9.2, [2, 3, 3, 4, 4, 5], inclina)
    t.elipse(18.5, y + 4, 5.6, 4.6, [4, 5, 5])
    t.poligono([(13, y - 8), (10, y - 14), (16, y - 10), (16, y - 15), (20, y - 8)], 4)
    t.poligono([(24, y - 4), (31, y - 1), (24, y + 2)], 7); t.poligono([(24, y - 4), (30, y - 1.4), (24, y - 1.5)], 8)
    t.poligono([(8, y + 2), (24, y + 3), (24, y + 6), (8, y + 5)], 12); t.poligono([(8, y + 4), (24, y + 5), (24, y + 6), (8, y + 5)], 11)
    t.poligono([(9, y + 3), (3, y + 5 - cauda), (4, y + 9 - cauda), (10, y + 6)], 12)
    if olho:
        t.elipse(20.5, y - 3, 3, 3.4, [9]); t.elipse(21.6, y - 2.6, 1.5, 2, [10]); t.set(21, int(y - 4), 9)
    else:
        for x in range(18, 23): t.set(x, int(y - 2), 10)
    t.elipse(11.5, y + 1 + asa * -3, 5, 3.4, [1, 2, 3, 4], asa)
    t.contorno(1)
    return t

def cristalho(passo=0, encolhido=False):
    """Cristalho: caracol de barro com concha de cristais azuis."""
    t = Tela(32, 32); e = 3 if encolhido else 0
    t.elipse(15, 27, 12 + passo, 3.4, [12, 13, 14])
    if not encolhido:
        t.elipse(25 + passo, 22, 4.2, 5.4, [12, 13, 14, 15])
        for x in (24, 28): t.poligono([(x + passo, 18), (x + 1 + passo, 11), (x + 2 + passo, 18)], 13)
        t.elipse(26.5 + passo, 21.5, 1.6, 2.2, [10]); t.elipse(27.2 + passo, 22, .9, 1.4, [11])
    t.elipse(13, 21 + e, 9, 6.5, [2, 3, 3, 4, 5])
    for x, h, w in ((6, 9, 3), (13, 15, 4), (20, 10, 3)):
        b = 20 + e
        t.poligono([(x - w, b), (x - w + 1, b - h + 3), (x, b - h), (x + w, b - h + 4), (x + w, b)], 7)
        t.poligono([(x - w, b), (x - w + 1, b - h + 3), (x, b - h), (x, b)], 8)
        t.poligono([(x - w + 1, b - 1), (x - w + 1.6, b - h + 4), (x - 1, b - h + 2), (x - 1, b - 1)], 9)
    t.contorno(1)
    return t

def ruido(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 982451653) & 0xFFFFFFFF
    n = (n ^ n >> 13) * 1274126177 & 0xFFFFFFFF
    return (n ^ n >> 16) & 255

def bloco(tipo):
    """Blocos 16x16 do cenario: pedra violeta, musgo turquesa e barro."""
    t = Tela(16, 16)
    def pedra():
        for y in range(16):
            for x in range(16):
                lin = y // 8; ax = (x + (8 if lin else 0)) % 16; ay = y % 8
                c = 3
                if ay == 7 or ax == 15: c = 1
                elif ay == 0 or ax == 0: c = 4
                elif ay == 6 or ax == 14: c = 2
                t.set(x, y, c)
    if tipo in ("chao", "chao_esq", "chao_dir"):
        pedra()
        for x in range(16):
            h = 4 + [0, 1, 2, 2, 1, 0, 0, 1, 2, 3, 2, 1, 0, 0, 1, 1][x]
            for y in range(h): t.set(x, y, 12 if y < 2 else 11 if y < h - 1 else 10)
        if tipo == "chao_esq":
            for y in range(16): t.set(0, y, 1); t.set(1, y, 5 if y > 5 else 12)
            t.set(0, 0, 0)
        if tipo == "chao_dir":
            for y in range(16): t.set(15, y, 1); t.set(14, y, 2 if y > 5 else 11)
            t.set(15, 0, 0)
    elif tipo == "pedra": pedra()
    elif tipo == "terra":
        for y in range(16):
            for x in range(16): t.set(x, y, 2)
        for cx, cy, r in ((4, 4, 2.4), (12, 11, 2.8), (11, 3, 1.4), (3, 12, 1.6)): t.elipse(cx, cy, r, r * .8, [1, 3, 4])
    elif tipo in ("ponte", "ponte_ponta"):
        for x in range(16):
            for y in range(7): t.set(x, y, 9 if y == 0 else 8 if y < 3 else 7 if y < 5 else 6)
            if x % 8 == 7:
                for y in range(7): t.set(x, y, 6)
        if tipo == "ponte_ponta":
            for y in range(7, 16):
                for x in range(6, 10): t.set(x, y, 8 if x == 6 else 7 if x < 9 else 6)
    elif tipo == "cristal":
        for x, h, w in ((4, 9, 2.5), (9, 14, 3), (13, 7, 2)):
            t.poligono([(x - w, 16), (x - w, 18 - h), (x, 16 - h), (x + w, 18 - h), (x + w, 16)], 11)
            t.poligono([(x - w, 16), (x - w, 18 - h), (x, 16 - h), (x, 16)], 12)
        t.contorno(10)
    elif tipo == "flor":
        t.poligono([(7, 16), (7, 8), (9, 8), (9, 16)], 11); t.elipse(4.5, 12.5, 2.5, 1.4, [11, 12], .5)
        for a in range(5): t.elipse(8 + 3 * math.cos(a * 1.2566 - 1.57), 5.5 + 3 * math.sin(a * 1.2566 - 1.57), 2, 2, [7, 8, 9])
        t.elipse(8, 5.5, 1.5, 1.5, [15]); t.contorno(1)
    elif tipo == "estrelas":
        for x, y in ((3, 4), (11, 10)): t.set(x, y, 15)
        for x, y in ((13, 2), (6, 13)): t.set(x, y, 5)
    elif tipo == "serra":
        for x in range(16):
            topo = abs(x - 8)
            for y in range(topo + 2, 16): t.set(x, y, 14 if x < 8 and y < topo + 6 else 13)
    elif tipo == "serra_base":
        for y in range(16):
            for x in range(16): t.set(x, y, 13)
    elif tipo == "nuvem_e":
        t.elipse(12, 9, 7, 5, [14, 5, 5, 15])
        for x in range(7, 16):
            for y in range(11, 14): t.set(x, y, 5 if y < 13 else 14)
    elif tipo == "nuvem_d":
        t.elipse(3, 8, 7, 6, [14, 5, 5, 15])
        for x in range(0, 10):
            for y in range(11, 14): t.set(x, y, 5 if y < 13 else 14)
    return t

BLOCOS = ["vazio", "chao", "chao_esq", "chao_dir", "terra", "pedra", "ponte", "ponte_ponta",
          "cristal", "flor", "estrelas", "serra", "serra_base", "nuvem_e", "nuvem_d", "reserva"]
CENA = ["................", "..*......nd...*.", ".....*..........", "..nd........*...", "*.........c.....", ".......ippi.....",
        "...^.........^..", "..^s^.......^s^.", ".^sss^.f...^sssc", "[=====]..[======", "ttttttt##ttttttt", "ttttttt##ttttttt", "ttttttttttttttttt"[:16], "tttttttttttttttt"]
LEG = {".": 0, "=": 1, "[": 2, "]": 3, "t": 4, "#": 5, "p": 6, "i": 7, "c": 8, "f": 9, "*": 10, "^": 11, "s": 12, "n": 13, "d": 14}

def folha(telas, colunas, lado):
    im = Image.new("P", (colunas * lado, math.ceil(len(telas) / colunas) * lado))
    for i, t in enumerate(telas): im.paste(t.imagem(), (i % colunas * lado, i // colunas * lado))
    return im

def com_paleta(im, *pals):
    """Cada paleta de 16 cores vira uma faixa de 16 indices; o PNG guarda as cores exatas do SNES."""
    v = []
    for p in pals:
        for c in p:
            for k in (0, 2, 4): q = round(int(c[k:k + 2], 16) * 31 / 255); v.append(q << 3 | q >> 2)
    im.putpalette(v); return im

def gerar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    quadros = {"parado_1": tuim(), "parado_2": tuim(corpo=1, olho=False), "andar_1": tuim(pes=(3, -3), cauda=1), "andar_2": tuim(corpo=-1, pes=(0, 0)),
               "andar_3": tuim(pes=(-3, 3), cauda=-1), "pular": tuim(corpo=-3, asa=.9, pes=(-2, -2), cauda=3), "cair": tuim(corpo=-2, asa=-.7, pes=(2, 2), cauda=-3),
               "planar": tuim(corpo=-1, asa=.4, pes=(-3, -3), inclina=.3), "inimigo_1": cristalho(), "inimigo_2": cristalho(1), "inimigo_3": cristalho(-1), "inimigo_encolhido": cristalho(0, True)}
    spr = folha(list(quadros.values()), 4, 32)
    cen = folha([bloco(b) for b in BLOCOS], 8, 16)
    for im, nome in ((spr, "sprites"), (cen, "cenario")):
        (pasta / f"{nome}.chr").write_bytes(b"".join(chr_tile(t, 4) for t in tiles_de(im)))
    (pasta / "tuim.pal").write_bytes(pal_bgr555(PAL_TUIM)); (pasta / "cristalho.pal").write_bytes(pal_bgr555(PAL_CRISTAL)); (pasta / "cenario.pal").write_bytes(pal_bgr555(PAL_CENARIO))
    mapa = bytearray()
    linhas = CENA + ["t" * 16] * (16 - len(CENA))
    for y in range(32):
        for x in range(32):
            b = LEG[linhas[y // 2][x // 2]]
            mapa += ((b // 8 * 2 + y % 2) * 16 + b % 8 * 2 + x % 2).to_bytes(2, "little")
    (pasta / "cena.map").write_bytes(mapa)
    vis = spr.copy(); vis.paste(vis.crop((0, 64, 128, 96)).point(lambda v: v + 16 if v else 0), (0, 64))
    com_paleta(vis, PAL_TUIM, PAL_CRISTAL).save(pasta / "sprites.png", transparency=0); com_paleta(cen.copy(), PAL_CENARIO).save(pasta / "cenario.png")
    info = {"formato": "4bpp planar SNES; cores BGR555; indice 0 transparente",
            "vram_em_words": {"cenario.chr": "0x0000", "cena.map": "0x1000", "sprites.chr": "0x4000"},
            "cgram_em_cores": {"cenario.pal": 0, "tuim.pal": 128, "cristalho.pal": 144},
            "registradores": {"BGMODE $2105": "0x01", "BG1SC $2107": "0x10", "BG12NBA $210B": "0x00", "OBSEL $2101": "0x62 (16x16 e 32x32, base 0x4000)"},
            "sprites_32x32": {n: {"tile": (i // 4) * 64 + (i % 4) * 4, "paleta_obj": 0 if i < 8 else 1} for i, n in enumerate(quadros)},
            "blocos_16x16": {n: {"tile": (i // 8) * 32 + (i % 8) * 2} for i, n in enumerate(BLOCOS)}}
    (pasta / "mapa_vram_cgram.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Pronto: arquivos em {pasta}")

def converter(png, bpp):
    im = Image.open(png)
    if im.mode != "P": sys.exit("Erro: o PNG precisa ser indexado (com paleta).")
    if im.width % 8 or im.height % 8: sys.exit("Erro: largura e altura devem ser multiplas de 8.")
    n = 1 << bpp; unicos, onde, mapa = [], {}, bytearray()
    for i, px in enumerate(tiles_de(im)):
        faixa = {c // n for c in px if c % n}
        if len(faixa) > 1 or max(px) // n > 7: sys.exit(f"Erro: o tile {i} usa mais de uma paleta de {n} cores.")
        pal = faixa.pop() if faixa else 0; px = bytes(c % n for c in px)
        if px not in onde:
            idx = len(unicos); unicos.append(px)
            for v in range(4):
                q = bytes(px[(7 - y if v & 2 else y) * 8 + (7 - x if v & 1 else x)] for y in range(8) for x in range(8)); onde.setdefault(q, (idx, v))
        idx, v = onde[px]
        if idx > 1023: sys.exit("Erro: mais de 1024 tiles diferentes.")
        mapa += (idx | pal << 10 | (v & 1) << 14 | (v >> 1) << 15).to_bytes(2, "little")
    p = im.getpalette(); cores = ["%02X%02X%02X" % tuple(p[i:i + 3]) for i in range(0, len(p), 3)]
    png.with_suffix(".chr").write_bytes(b"".join(chr_tile(t, bpp) for t in unicos)); png.with_suffix(".map").write_bytes(mapa); png.with_suffix(".pal").write_bytes(pal_bgr555(cores[:256]))
    print(f"Pronto: {len(unicos)} tiles unicos de {len(mapa) // 2}")

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("gerar"); q.add_argument("pasta", type=Path, nargs="?", default=Path("graficos"))
    q = s.add_parser("converter"); q.add_argument("png", type=Path); q.add_argument("--bpp", type=int, choices=(2, 4, 8), default=4)
    x = a.parse_args()
    gerar(x.pasta) if x.cmd == "gerar" else converter(x.png, x.bpp)
