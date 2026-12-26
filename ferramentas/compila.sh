# compila.sh nome
cd /home/claude/rw/jogo; G=/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64; export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=/home/claude/rw/ricky.keystore GODOT_ANDROID_KEYSTORE_RELEASE_USER=ricky GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="$(cat /home/claude/rw/chave.txt)"
$G --headless --import >/dev/null 2>&1
$G --headless --export-release Windows ../sai/$1.exe 2>&1 | grep -E "ERROR|WARN" | head -5
$G --headless --export-release Android ../sai/$1.apk 2>&1 | grep -E "ERROR|WARN" | head -8
ls -la ../sai; /home/claude/sdk/build-tools/35.0.0/aapt dump badging ../sai/$1.apk | grep -E "^package|native|application-label:|sdkVersion|targetSdk"
