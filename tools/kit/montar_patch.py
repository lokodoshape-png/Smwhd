#!/usr/bin/env python3
"""Edita os graficos da sua propria ROM de SNES (LoROM) e gera um patch BPS.

  python montar_patch.py extrair  original.sfc pasta
  python montar_patch.py montar   original.sfc pasta saida.bps [--rom modificada.sfc]
  python montar_patch.py criar    original.sfc modificada.sfc saida.bps
  python montar_patch.py aplicar  original.sfc patch.bps saida.sfc
  python montar_patch.py testar   original.sfc

A pasta pode ter:
  GFX00.png ... GFX33.png  graficos extraidos e editados (mantenha tamanho e modo indexado)
  edicoes.txt              uma por linha:  $00A300: EA EA        (novos bytes)
                                           $00A300: 8B 20 = EA EA (so aplica se os antigos conferirem)
  $108000_nome.bin         binario gravado no endereco SNES indicado

Requer: pip install pillow
"""
import argparse, re, sys, zlib
from pathlib import Path

TAB_LO, TAB_HI, TAB_BANK, TAB_N = 0x3992, 0x39C4, 0x39F6, 0x32   # $00:B992, $00:B9C4, $00:B9F6
FIXOS = {0x32: 0x43FC0, 0x33: 0x40000}                          # $08:BFC0 e $08:8000, sem tabela
BPP2 = {0x28, 0x29, 0x2A, 0x2B, 0x2F}
SEM_PNG = {0x27}                                                # Mode 7: extraido como .bin

class Erro(Exception):
    pass

# ---------- enderecos e cabecalho ----------
def pc_para_snes(pc):
    return pc >> 15, 0x8000 | pc & 0x7FFF

def snes_para_pc(end):
    banco, a = end >> 16 & 0x7F, end & 0xFFFF
    if a < 0x8000:
        raise Erro(f"${end:06X} nao e um endereco de ROM em LoROM")
    return banco << 15 | a & 0x7FFF

def ler_rom(caminho):
    d = Path(caminho).read_bytes()
    if len(d) % 1024 == 512:
        d = d[512:]
    if len(d) < 0x8000 or len(d) % 0x8000:
        raise Erro("tamanho de ROM invalido")
    if int.from_bytes(d[0x7FDC:0x7FDE], "little") ^ int.from_bytes(d[0x7FDE:0x7FE0], "little") != 0xFFFF:
        raise Erro("cabecalho LoROM nao encontrado em $00:FFC0")
    return d

def corrigir_checksum(rom):
    rom[0x7FDC:0x7FE0] = b"\xFF\xFF\x00\x00"
    n, base = len(rom), 1
    while base * 2 <= n:
        base *= 2
    soma = sum(rom[:base])
    if n > base:
        soma += sum(rom[base:]) * (base // (n - base))
    soma &= 0xFFFF
    rom[0x7FDC:0x7FDE] = (soma ^ 0xFFFF).to_bytes(2, "little")
    rom[0x7FDE:0x7FE0] = soma.to_bytes(2, "little")

# ---------- LC_LZ2 ----------
def lz2_descomprimir(d, i=0, limite=0x10000):
    ini, o = i, bytearray()
    try:
        while True:
            h = d[i]; i += 1
            if h == 0xFF:
                return bytes(o), i - ini
            c, n = h >> 5, (h & 31) + 1
            if c == 7:
                c, n = h >> 2 & 7, ((h & 3) << 8 | d[i]) + 1; i += 1
            if len(o) + n > limite:
                raise Erro("dados LC_LZ2 grandes demais")
            if c == 0:
                if i + n > len(d): raise IndexError
                o += d[i:i + n]; i += n
            elif c == 1:
                o += bytes([d[i]]) * n; i += 1
            elif c == 2:
                o += (d[i:i + 2] * (n // 2 + 1))[:n]; i += 2
            elif c == 3:
                o += bytes((d[i] + k) & 255 for k in range(n)); i += 1
            elif c == 4:
                p = d[i] << 8 | d[i + 1]; i += 2
                if p >= len(o): raise Erro("referencia LC_LZ2 invalida")
                for k in range(n): o.append(o[p + k])
            else:
                raise Erro(f"comando LC_LZ2 desconhecido: {c}")
    except IndexError:
        raise Erro("dados LC_LZ2 truncados") from None

def lz2_comprimir(d):
    n, MAX = len(d), 1024
    vistos, longo = {}, [(0, 0)] * n                 # maior repeticao anterior em cada posicao
    for i in range(n):
        ch = d[i:i + 3]
        if len(ch) == 3:
            melhor, onde = 0, 0
            for p in reversed(vistos.get(ch, [])[-256:]):
                k = 3
                while k < MAX and i + k < n and d[p + k] == d[i + k]: k += 1
                if k > melhor:
                    melhor, onde = k, p
                    if k == MAX: break
            longo[i] = melhor, onde
            vistos.setdefault(ch, []).append(i)
    r1, r2, r3 = [1] * (n + 1), [2] * (n + 2), [1] * (n + 1)
    for i in range(n - 2, -1, -1):
        if d[i + 1] == d[i]: r1[i] = r1[i + 1] + 1
        if d[i + 1] == (d[i] + 1) & 255: r3[i] = r3[i + 1] + 1
    for i in range(n - 3, -1, -1):
        if d[i + 2] == d[i]: r2[i] = r2[i + 1] + 1
    custo, passo = [0] * (n + 1), [None] * n         # menor custo de tras para a frente
    for i in range(n - 1, -1, -1):
        m, e = 1 << 60, None
        for t in list(range(1, min(32, n - i) + 1)) + list(range(64, min(MAX, n - i) + 1, 32)):
            v = custo[i + t] + t + (1 if t <= 32 else 2)
            if v < m: m, e = v, (0, t, 0)
        for c, q, arg, p in ((1, r1[i], 1, 0), (2, r2[i] if i + 1 < n else 0, 2, 0), (3, r3[i], 1, 0), (4, longo[i][0], 2, longo[i][1])):
            q = min(q, MAX, n - i)
            for t in {q, *range(2, min(q, 32) + 1)}:
                if t < 2: continue
                v = custo[i + t] + arg + (1 if t <= 32 else 2)
                if v < m: m, e = v, (c, t, p)
        custo[i], passo[i] = m, e
    o, i = bytearray(), 0
    while i < n:
        c, t, p = passo[i]
        if t <= 32: o.append(c << 5 | t - 1)
        else: o += bytes([0xE0 | c << 2 | t - 1 >> 8, t - 1 & 255])
        o += d[i:i + t] if c == 0 else d[i:i + 1] if c in (1, 3) else d[i:i + 2] if c == 2 else bytes([p >> 8, p & 255])
        i += t
    o.append(0xFF)
    if lz2_descomprimir(o)[0] != bytes(d):
        raise Erro("falha interna na compressao LC_LZ2")
    return bytes(o)

# ---------- tiles <-> PNG ----------
def tiles_para_pixels(d, bpp):
    tam, tiles = bpp * 8, []
    for t in range(0, len(d) - tam + 1, tam):
        px = bytearray(64)
        for y in range(8):
            pl = [d[t + y * 2], d[t + y * 2 + 1]]
            if bpp == 3: pl.append(d[t + 16 + y])
            if bpp == 4: pl += [d[t + 16 + y * 2], d[t + 17 + y * 2]]
            for x in range(8):
                px[y * 8 + x] = sum((b >> 7 - x & 1) << k for k, b in enumerate(pl))
        tiles.append(bytes(px))
    return tiles

def pixels_para_tiles(tiles, bpp):
    o = bytearray()
    for px in tiles:
        b = [bytes(sum((px[y * 8 + x] >> k & 1) << 7 - x for x in range(8)) for y in range(8)) for k in range(bpp)]
        for y in range(8): o += bytes([b[0][y], b[1][y]])
        if bpp == 3: o += b[2]
        if bpp == 4:
            for y in range(8): o += bytes([b[2][y], b[3][y]])
    return bytes(o)

def salvar_png(caminho, d, bpp):
    from PIL import Image
    tiles = tiles_para_pixels(d, bpp)
    im = Image.new("P", (128, (len(tiles) + 15) // 16 * 8))
    n = 1 << bpp
    im.putpalette([v for i in range(n) for v in [i * 255 // (n - 1)] * 3])
    for i, px in enumerate(tiles):
        im.paste(Image.frombytes("P", (8, 8), px), (i % 16 * 8, i // 16 * 8))
    im.save(caminho, bits=bpp if bpp in (2, 4) else 4)

def ler_png(caminho, bpp, tamanho):
    from PIL import Image
    im, n = Image.open(caminho), tamanho // (bpp * 8)
    alt = (n + 15) // 16 * 8
    if im.mode != "P": raise Erro(f"{caminho.name}: salve como PNG indexado (com paleta), sem converter para RGB")
    if im.size != (128, alt): raise Erro(f"{caminho.name}: o tamanho deve ser 128x{alt}, mas esta {im.size[0]}x{im.size[1]}")
    tiles = []
    for i in range(n):
        x, y = i % 16 * 8, i // 16 * 8
        px = im.crop((x, y, x + 8, y + 8)).tobytes()
        if max(px) >= 1 << bpp:
            raise Erro(f"{caminho.name}: tile {i} (0x{i:02X}, coluna {i % 16}, linha {i // 16}) usa a cor {max(px)}; o maximo e {(1 << bpp) - 1}")
        tiles.append(px)
    return pixels_para_tiles(tiles, bpp)

# ---------- montagem ----------
def bancos(rom):
    for i in range(TAB_N):
        yield i, rom[TAB_BANK + i] % 128 << 15 | (rom[TAB_HI + i] << 8 | rom[TAB_LO + i]) & 0x7FFF
    yield from FIXOS.items()

def extrair(rom, pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    for i, pc in bancos(rom):
        d, _ = lz2_descomprimir(rom, pc)
        if i in SEM_PNG: (pasta / f"GFX{i:02X}_mode7.bin.txt").write_text(d.hex(" ", 24))
        else: salvar_png(pasta / f"GFX{i:02X}.png", d, 2 if i in BPP2 else 3)

class Espaco:
    """Area nova no fim da ROM; cada bloco cabe num so banco e leva a marca RATS ("STAR")."""
    def __init__(self, rom): self.rom, self.pos = rom, None
    def gravar(self, d):
        if len(d) > 0x7FF0: raise Erro("bloco grande demais para um banco")
        if self.pos is None:
            self.pos = len(self.rom)
            novo = max(0x100000, len(self.rom) * 2)
            if novo > 0x400000: raise Erro("nao ha espaco para expandir a ROM")
            self.rom.extend(bytes(novo - len(self.rom)))
            self.rom[0x7FD7] = (novo // 1024).bit_length() - 1
        if (self.pos & 0x7FFF) + len(d) + 8 > 0x8000: self.pos = (self.pos | 0x7FFF) + 1
        if self.pos + len(d) + 8 > len(self.rom): raise Erro("a area expandida acabou")
        t = len(d) - 1
        self.rom[self.pos:self.pos + 8] = b"STAR" + t.to_bytes(2, "little") + (t ^ 0xFFFF).to_bytes(2, "little")
        pc = self.pos + 8
        self.rom[pc:pc + len(d)] = d
        self.pos = pc + len(d)
        return pc

def montar(original, pasta):
    rom, esp = bytearray(original), Espaco(None)
    esp.rom = rom
    ordem = sorted(pasta.glob("$*.bin"))
    for i, pc in list(bancos(original)):
        png = pasta / f"GFX{i:02X}.png"
        if i in SEM_PNG or not png.exists(): continue
        antes, usado = lz2_descomprimir(original, pc)
        novo = ler_png(png, 2 if i in BPP2 else 3, len(antes))
        if novo == antes: continue
        z = lz2_comprimir(novo)
        if len(z) <= usado:
            rom[pc:pc + len(z)] = z
            print(f"GFX{i:02X}: {len(z)} de {usado} bytes, no mesmo lugar")
        elif i in FIXOS:
            raise Erro(f"GFX{i:02X}: comprimido ficou com {len(z)} bytes e so cabem {usado}. Este banco tem endereco fixo; simplifique alguns tiles")
        else:
            b, a = pc_para_snes(esp.gravar(z))
            rom[TAB_LO + i], rom[TAB_HI + i], rom[TAB_BANK + i] = a & 255, a >> 8, b
            print(f"GFX{i:02X}: {len(z)} bytes, movido para ${b:02X}:{a:04X}")
    def escrever(end, d, nome):
        pc = snes_para_pc(end)
        if pc + len(d) > len(rom): raise Erro(f"{nome}: ${end:06X} fica fora da ROM")
        rom[pc:pc + len(d)] = d
    for f in ordem:
        m = re.match(r"\$([0-9A-Fa-f]{6})", f.name)
        if not m: raise Erro(f"{f.name}: o nome deve comecar com o endereco, como $108000_nome.bin")
        escrever(int(m[1], 16), f.read_bytes(), f.name)
    txt = pasta / "edicoes.txt"
    for n, linha in enumerate(txt.read_text(encoding="utf-8").splitlines() if txt.exists() else [], 1):
        linha = linha.split(";")[0].strip()
        if not linha: continue
        m = re.fullmatch(r"\$?([0-9A-Fa-f]{6})\s*:\s*(?:([0-9A-Fa-f\s]+)=)?([0-9A-Fa-f\s]+)", linha)
        if not m: raise Erro(f"edicoes.txt, linha {n}: formato invalido")
        try: velho, novo = bytes.fromhex(m[2] or ""), bytes.fromhex(m[3])
        except ValueError: raise Erro(f"edicoes.txt, linha {n}: byte incompleto") from None
        pc = snes_para_pc(int(m[1], 16))
        if velho and bytes(rom[pc:pc + len(velho)]) != velho: raise Erro(f"edicoes.txt, linha {n}: os bytes atuais nao conferem")
        escrever(int(m[1], 16), novo, f"edicoes.txt, linha {n}")
    if bytes(rom) != original: corrigir_checksum(rom)
    return bytes(rom)

# ---------- BPS ----------
def bps_num(n):
    o = bytearray()
    while True:
        x, n = n & 127, n >> 7
        if n == 0: o.append(x | 128); return bytes(o)
        o.append(x); n -= 1

def iguais(a, i, b, j):
    k, m = 0, min(len(a) - i, len(b) - j)
    while k < m:
        t = min(4096, m - k)
        if a[i + k:i + k + t] == b[j + k:j + k + t]: k += t; continue
        while a[i + k] == b[j + k]: k += 1
        break
    return k

def bps_criar(s, t):
    o = bytearray(b"BPS1" + bps_num(len(s)) + bps_num(len(t)) + bps_num(0))
    idx = {s[i:i + 8]: i for i in range(len(s) - 8, -1, -1)}
    lit, i, so, to = bytearray(), 0, 0, 0
    def soltar():
        if lit: o.extend(bps_num(len(lit) - 1 << 2 | 1) + lit); lit.clear()
    while i < len(t):
        mesmo = iguais(s, i, t, i) if i < len(s) else 0
        copia = repete = 0; j = None
        if mesmo < 32:
            j = idx.get(t[i:i + 8])
            if j is not None: copia = iguais(s, j, t, i)
            if i and copia < 32: repete = iguais(t, i - 1, t, i)
        q = max(mesmo, copia, repete)
        if q < 8: lit.append(t[i]); i += 1; continue
        soltar()
        if q == mesmo: o += bps_num(q - 1 << 2)
        elif q == copia: o += bps_num(q - 1 << 2 | 2) + bps_num(abs(j - so) << 1 | (j < so)); so = j + q
        else: o += bps_num(q - 1 << 2 | 3) + bps_num(abs(i - 1 - to) << 1 | (i - 1 < to)); to = i - 1 + q
        i += q
    soltar()
    o += zlib.crc32(s).to_bytes(4, "little") + zlib.crc32(t).to_bytes(4, "little")
    p = bytes(o + zlib.crc32(o).to_bytes(4, "little"))
    if bps_aplicar(s, p) != t: raise Erro("o patch gerado nao reproduz a ROM modificada")
    return p

def bps_aplicar(s, p):
    if len(p) < 19 or p[:4] != b"BPS1" or zlib.crc32(p[:-4]) != int.from_bytes(p[-4:], "little"): raise Erro("patch BPS danificado")
    i, fim = 4, len(p) - 12
    def num():
        nonlocal i
        v, k = 0, 1
        while True:
            if i >= fim: raise Erro("patch BPS truncado")
            x = p[i]; i += 1; v += (x & 127) * k
            if x & 128: return v
            k <<= 7; v += k
    ts, tt = num(), num(); m = num(); i += m
    if len(s) != ts or zlib.crc32(s) != int.from_bytes(p[-12:-8], "little"): raise Erro("este patch foi feito para outra ROM")
    t, so, to = bytearray(), 0, 0
    while i < fim:
        v = num(); c, n = v & 3, (v >> 2) + 1
        if len(t) + n > tt: raise Erro("patch BPS invalido")
        if c == 0: t += s[len(t):len(t) + n]
        elif c == 1: t += p[i:i + n]; i += n
        else:
            d = num(); d = -(d >> 1) if d & 1 else d >> 1
            if c == 2:
                so += d
                if so < 0 or so + n > len(s): raise Erro("patch BPS invalido")
                t += s[so:so + n]; so += n
            else:
                to += d
                if not 0 <= to < len(t): raise Erro("patch BPS invalido")
                bloco = t[to:to + n]                      # sobreposicao: repete o trecho ja escrito
                t += (bloco * (n // len(bloco) + 1))[:n]; to += n
    if len(t) != tt or zlib.crc32(t) != int.from_bytes(p[-8:-4], "little"): raise Erro("resultado do patch nao confere")
    return bytes(t)

def testar(rom):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        if montar(rom, d) != rom: raise Erro("pasta vazia deveria manter a ROM identica")
        extrair(rom, d)
        if montar(rom, d) != rom: raise Erro("PNGs sem edicao deveriam manter a ROM identica")
    for i, pc in bancos(rom): lz2_comprimir(lz2_descomprimir(rom, pc)[0])
    print("Tudo certo: extracao, PNG, compressao e remontagem conferem com a sua ROM.")

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    for nome, args in (("extrair", "rom pasta"), ("montar", "rom pasta bps"), ("criar", "rom modificada bps"), ("aplicar", "rom bps saida"), ("testar", "rom")):
        q = s.add_parser(nome)
        for x in args.split(): q.add_argument(x, type=Path)
        if nome == "montar": q.add_argument("--rom", dest="salvar", type=Path)
    x = a.parse_args()
    rom = ler_rom(x.rom)
    if x.cmd == "extrair": extrair(rom, x.pasta); print(f"PNGs em {x.pasta}")
    elif x.cmd == "testar": testar(rom)
    elif x.cmd == "aplicar": x.saida.write_bytes(bps_aplicar(rom, x.bps.read_bytes())); print(f"Pronto: {x.saida}")
    else:
        if x.cmd == "montar" and not x.pasta.is_dir(): raise Erro(f"pasta nao encontrada: {x.pasta}")
        nova = montar(rom, x.pasta) if x.cmd == "montar" else ler_rom(x.modificada)
        p = bps_criar(rom, nova); x.bps.write_bytes(p)
        if x.cmd == "montar" and x.salvar: x.salvar.write_bytes(nova)
        print(f"Pronto: {x.bps} ({len(p)} bytes), aplicado e conferido")

if __name__ == "__main__":
    try: main()
    except (Erro, OSError) as e: sys.exit(f"Erro: {e}")
