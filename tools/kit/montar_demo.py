#!/usr/bin/env python3
"""Gera os graficos, monta demo.sfc (precisa do cc65: ca65 e ld65) e corrige o checksum."""
import os, subprocess, sys
from pathlib import Path
import montar_patch as m
os.chdir(Path(__file__).resolve().parent)
for c in ([sys.executable, "gerar_graficos.py", "gerar"], ["ca65", "demo.s", "-o", "demo.o"], ["ld65", "-C", "demo.cfg", "demo.o", "-o", "demo.sfc"]):
    subprocess.run(c, check=True)
r = bytearray(Path("demo.sfc").read_bytes()); m.corrigir_checksum(r); Path("demo.sfc").write_bytes(r)
Path("demo.o").unlink(); print("Pronto: demo.sfc")
