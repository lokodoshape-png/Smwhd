# foto.sh saida n args...
cd /home/claude/rw/jogo; G=/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64; o=$1; n=$2; shift 2
pgrep -f "Xvfb :9" >/dev/null || (Xvfb :9 -screen 0 1280x720x24 >/dev/null 2>&1 &) ; sleep 1
DISPLAY=:9 timeout 100 $G --rendering-driver opengl3 --audio-driver Dummy --resolution 1280x720 -- --foto $o --n $n "$@" 2>&1 | grep -E -A1 "ERROR" | head -8
