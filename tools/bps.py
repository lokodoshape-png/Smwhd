#!/usr/bin/env python3
"""Cria e aplica patches BPS.
  python bps.py criar   original.sfc modificada.sfc saida.bps
  python bps.py aplicar original.sfc patch.bps      saida.sfc
O patch guarda so as diferencas; distribua o patch, nunca a ROM."""
import sys, zlib

def enc(n):
    o = bytearray()
    while True:
        x = n & 0x7f; n >>= 7
        if n == 0: o.append(x | 0x80); return bytes(o)
        o.append(x); n -= 1

def create(s, t):
    o = bytearray(b'BPS1' + enc(len(s)) + enc(len(t)) + enc(0))
    index = {s[i:i+8]: i for i in range(len(s) - 8, -1, -1)}
    lit = bytearray(); i = src = 0
    def flush():
        if lit: o.extend(enc((len(lit) - 1) << 2 | 1) + lit); lit.clear()
    def run(a, ai, b, bi):
        n = 0
        while ai + n < len(a) and bi + n < len(b) and a[ai+n] == b[bi+n]: n += 1
        return n
    while i < len(t):
        same = run(s, i, t, i) if i < len(s) else 0
        j = index.get(t[i:i+8]) if same < 32 else None
        copy = run(s, j, t, i) if j is not None else 0
        rep = run(t, i - 1, t, i) if i and same < 32 and copy < 32 else 0
        best = max(same, copy, rep)
        if best < 8: lit.append(t[i]); i += 1; continue
        flush()
        if best == same: o += enc((same - 1) << 2)
        elif best == copy:
            d = j - src; o += enc((copy - 1) << 2 | 2) + enc(abs(d) << 1 | (d < 0)); src = j + copy
        else:
            d = i - 1 - create.tgt; o += enc((rep - 1) << 2 | 3) + enc(abs(d) << 1 | (d < 0)); create.tgt = i - 1 + rep
        i += best
    flush()
    o += zlib.crc32(s).to_bytes(4, 'little') + zlib.crc32(t).to_bytes(4, 'little')
    return bytes(o + zlib.crc32(o).to_bytes(4, 'little'))
create.tgt = 0

def apply(s, p):
    if p[:4] != b'BPS1' or zlib.crc32(p[:-4]) != int.from_bytes(p[-4:], 'little'): raise ValueError('patch danificado')
    i = 4
    def num():
        nonlocal i
        v, sh = 0, 1
        while True:
            x = p[i]; i += 1; v += (x & 0x7f) * sh
            if x & 0x80: return v
            sh <<= 7; v += sh
    ss, ts = num(), num(); m = num(); i += m
    if len(s) == ss + 512: s = s[512:]
    if len(s) != ss or zlib.crc32(s) != int.from_bytes(p[-12:-8], 'little'): raise ValueError('este patch e para outra versao do jogo')
    t = bytearray(); so = to = 0
    while i < len(p) - 12:
        v = num(); k, n = v & 3, (v >> 2) + 1
        if k == 0: t += s[len(t):len(t)+n]
        elif k == 1: t += p[i:i+n]; i += n
        else:
            d = num(); d = -(d >> 1) if d & 1 else d >> 1
            if k == 2: so += d; t += s[so:so+n]; so += n
            else:
                to += d
                for _ in range(n): t.append(t[to]); to += 1
    if len(t) != ts or zlib.crc32(t) != int.from_bytes(p[-8:-4], 'little'): raise ValueError('resultado invalido')
    return bytes(t)

if __name__ == '__main__':
    if len(sys.argv) != 5 or sys.argv[1] not in ('criar', 'aplicar'): sys.exit(__doc__)
    a, b = (open(f, 'rb').read() for f in sys.argv[2:4])
    try: r = create(a, b) if sys.argv[1] == 'criar' else apply(a, b)
    except ValueError as e: sys.exit(f'Erro: {e}')
    open(sys.argv[4], 'wb').write(r); print(f'Pronto: {sys.argv[4]} ({len(r)} bytes)')
