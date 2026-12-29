#!/bin/bash
# alc98.sh ids...  -> /tmp/alc/<id>.txt, 2 por vez
mkdir -p /tmp/alc; cd /home/claude/rwv/jogo
echo "$@" | tr ' ' '\n' | xargs -P 2 -n 6 bash -c 'l=$(echo "$@" | tr " " ","); timeout 900 /home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64 --headless -- --alcance $l --tudo 2>&1 | grep --line-buffered "^ALCANCE [0-9]" | while read -r x; do id=$(echo "$x" | cut -d" " -f2); echo "$x" > /tmp/alc/$id.txt; done' _
