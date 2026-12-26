cd /home/claude/rw/jogo; G=/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64
timeout ${LIM:-280} $G --headless -- --robo --testar "$@" 2>&1 | grep -vE "^Godot|^$" | cut -c1-420 | head -${N:-40}
