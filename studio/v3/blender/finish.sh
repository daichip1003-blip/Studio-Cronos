# from rendered light to what the page loads: finish.sh PYTHON STORYDIR FILMDIR YEARDIR SOUND.wav tall|wide   (run beside a folder for the finished frames)
P=$1 F=$2 G=$3 Y=$4 A=$5 K=$6; D=$(cd "$(dirname "$0")" && pwd); M=$D/../media; mkdir -p $M/year done_$K; [ $K = tall ] && { S="1080 2160"; s=720:1440; L=0251; X="640 1280"; } || { S="1600 900"; s=1120:630; L=0251; X="1280 720"; }
# the story (story.py, frames 0-233 in $F) and, after it, the sunrise of the first film (film.py, its frames 192-251 in $G) become one run of pictures
for i in 0 1 2; do $P $D/grade.py $F done_$K/story $K $S 3 $i & $P $D/grade.py $G done_$K/dawn $K $S 3 $i & wait; done
mkdir -p done_$K/run; for i in $(seq 0 233); do ln -sf ../story/${K}_$(printf %04d $i).jpg done_$K/run/$(printf %04d $i).jpg; done; for i in $(seq 192 251); do ln -sf ../dawn/${K}_$(printf %04d $i).jpg done_$K/run/$(printf %04d $((i + 42))).jpg; done
$P $D/melt.py done_$K $K
enc(){ ffmpeg -v error -y -framerate 24 -i done_$K/run/%04d.jpg -i $A -vf "$1,tpad=stop_mode=clone:stop_duration=1.25" -c:v libx264 -preset slow -crf $2 -maxrate $3 -bufsize 12M -pix_fmt yuv420p -profile:v high -g 48 -movflags +faststart -c:a aac -b:a 128k -shortest $M/film-$K$4.mp4; }
enc null 24 5500k ""; enc scale=$s:flags=lanczos 25.5 2600k -s
$P $D/grade.py $Y/ done_$K/year $K $X
$P - $K $M done_$K $L <<'E'
import sys; from PIL import Image
k, m, d, l = sys.argv[1:]; Image.open(f'{d}/dawn/{k}_{l}.jpg').save(f'{m}/end-{k}.webp', quality=74, method=6)
E
$P $D/join.py done_$K/year $K $M
ls -la $M | grep $K; du -ch $M/year/$K-* | tail -1
