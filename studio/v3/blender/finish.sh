# from rendered light to what the page loads: finish.sh PYTHON REELDIR SOUND.wav tall|wide   (REELDIR/ages holds the frames of ages.py reel; the finished ones go beside it)
P=$1 F=$2 A=$3 K=$4; D=$(cd "$(dirname "$0")" && pwd); M=$D/../media; [ $K = tall ] && { S="1080 2160"; s=720:1440; } || { S="1600 900"; s=1120:630; }
for i in 0 1 2 3; do $P $D/grade.py $F/ages $F/run $K $S 4 $i & done; wait
enc(){ ffmpeg -v error -y -framerate 24 -i $F/run/${K}_%04d.jpg -i $A -vf "$1,fade=in:0:8,tpad=stop_mode=clone:stop_duration=1.05" -c:v libx264 -preset slow -crf $2 -maxrate $3 -bufsize 12M -pix_fmt yuv420p -profile:v high -g 48 -movflags +faststart -c:a aac -b:a 128k -shortest $M/film-$K$4.mp4; }
enc null 22 6500k ""; enc scale=$s:flags=lanczos 24.5 2800k -s
$P - $K $M $F <<'EOF'
import sys; from PIL import Image
k, m, f = sys.argv[1:]
for n, i in (('end', 319), ('make', 214)): Image.open(f'{f}/run/{k}_{i:04d}.jpg').save(f'{m}/{n}-{k}.webp', quality=82, method=6)
EOF
ls -la $M | grep $K
