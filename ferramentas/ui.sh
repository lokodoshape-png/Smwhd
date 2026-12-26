cd /home/claude/rw/jogo; G=/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64; export XDG_DATA_HOME=/tmp/ui1 DISPLAY=:9
for p in $1; do timeout 170 $G --rendering-driver opengl3 --audio-driver Dummy --resolution 1280x720 -- --uiteste $p --fotos /tmp/uf 2>&1 | grep -E "^ok|FALHA|PARTE|SCRIPT ERROR|at: .*res" | head -80; done
