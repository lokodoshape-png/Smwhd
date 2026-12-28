cd /home/claude/rw/jogo; G=/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64
timeout 120 $G --headless --import 2>&1 | grep -E -A2 "SCRIPT ERROR|Parse" | grep -v Compile | head -${1:-24}
