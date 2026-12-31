# nome arquivo início duração qualidade [n = sem volta]
D=/home/claude/rw/jogo/filmes; U="/mnt/user-data/uploads/Games/Riky World/sprites"; H=/home/claude/intro/hist; L=/home/claude/intro/lab
sed -n 3,6p ogv.sh | sed "s/-q:v 8/-q:v \$Q/g" > /tmp/g.sh; . /tmp/g.sh
c(){ ffmpeg -v error -y -ss $3 -i "$2" -t $4 -an -c:v libx264 -crf 6 -preset veryfast c_$1.mp4; Q=$5; g $1 c_$1.mp4 $4; }
c quarto $H/quarto.mp4 0 3.7 8; c milhao $H/milhao.mp4 0 3.95 8; c susto $H/quarto.mp4 3.75 1.75 8; c rainha "$U/gv-rainha.mp4" 0 2.45 8; c enxame $H/enxame_ok.mp4 0 3.95 8
c portal "$U/gv-rainha.mp4" 2.5 7.4 7; c queda "$U/gv-queda.mp4" 0 2.4 8; c caiu $H/caiu.mp4 0 3.9 8
c viral $L/gv-viral.mp4 0 5.9 7; c chao $H/chao.mp4 0 3.95 8; c anjo $L/gv-anjo.mp4 0 5.9 7; c continua $H/continua.mp4 0 3.95 8; c fim $H/fim.mp4 0 3.95 8
ls -la $D/*.ogv | awk '{s+=$5; print $5,$9} END{print s}'
