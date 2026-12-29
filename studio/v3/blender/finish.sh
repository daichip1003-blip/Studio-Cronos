# from rendered light to what the page loads: finish.sh PYTHON FILMDIR YEARDIR SOUND.wav tall|wide   (run beside a folder for the finished frames)
P=$1 F=$2 Y=$3 A=$4 K=$5; D=$(cd "$(dirname "$0")" && pwd); M=$D/../media; mkdir -p $M/year done_$K; [ $K = tall ] && { S="1080 2160"; s=720:1440; L=0251; X="640 1280"; } || { S="1600 900"; s=1120:630; L=0251; X="1280 720"; }
for i in 0 1 2; do $P $D/grade.py $F done_$K $K $S 3 $i & done; wait
enc(){ ffmpeg -v error -y -framerate 24 -i done_$K/${K}_%04d.jpg -i $A -vf "$1" -c:v libx264 -preset slow -crf $2 -maxrate $3 -bufsize 12M -pix_fmt yuv420p -profile:v high -g 48 -movflags +faststart -c:a aac -b:a 128k -shortest $M/film-$K$4.mp4; }
enc null 24 5500k ""; enc scale=$s:flags=lanczos 25.5 2600k -s
$P $D/grade.py $Y/ done_$K/year $K $X
$P - $K $M done_$K $L <<'E'
import sys; from PIL import Image
k, m, d, l = sys.argv[1:]; Image.open(f'{d}/{k}_{l}.jpg').save(f'{m}/end-{k}.webp', quality=74, method=6)
for i in range(72): Image.open(f'{d}/year/{k}_{i:04d}.jpg').save(f'{m}/year/{k}-{i:02d}.webp', quality=56, method=6)
Image.open(f'{d}/year/{k}_0009.jpg').save(f'{m}/year-{k}.webp', quality=66, method=6)
E
ls -la $M | grep $K; du -ch $M/year/$K-* | tail -1
