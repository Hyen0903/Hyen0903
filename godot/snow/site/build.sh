#!/bin/bash
# 어디에나 올릴 수 있는 웹사이트 묶음을 만든다: build/snow-site/ 와 build/snow-site.zip
#   bash snow/site/build.sh [사이트 주소]   (주소를 적으면 링크를 붙였을 때 뜨는 그림이 그 주소를 가리킨다)
#   GODOT=고도 실행 파일, SLIM=가벼운 엔진(index.js, index.wasm.gz, worklet)이 든 폴더. 둘 다 없어도 된다
set -e
cd "$(dirname "$0")/../.."
OUT=build/snow-site; mkdir -p $OUT; rm -f $OUT/* build/snow-site.zip
${GODOT:-godot} --headless --path . --export-release "Web 빈 스노볼" $OUT/index.html
if [ "$SLIM" ]; then
	cp "$SLIM"/index.js "$SLIM"/index.wasm.gz "$SLIM"/*.worklet.js $OUT/
	sed -i -E "s/\"index.wasm\":[0-9]+/\"index.wasm\":$(gzip -dc $OUT/index.wasm.gz | wc -c)/" $OUT/index.html
else
	gzip -9 -k $OUT/index.wasm
fi
rm -f $OUT/index.wasm $OUT/index.png $OUT/index.icon.png $OUT/index.apple-touch-icon.png  # 30MB라 25MB까지만 받는 곳에 못 올린다. 압축본만 쓴다
cp snow/site/{cover.webp,icon.png,og.jpg,gaegu.woff2,credits.html,licenses.txt} ui/gaegu-LICENSE.txt $OUT/
touch $OUT/.nojekyll  # GitHub Pages가 파일을 건드리지 않게
[ -z "$1" ] || sed -i "s|content=\"og.jpg\"|content=\"${1%/}/og.jpg\"|" $OUT/index.html
! ls $OUT/song.* 2>/dev/null  # 남의 노래가 공개판에 섞이면 멈춘다
(cd $OUT && python3 -c "
import zipfile, pathlib
with zipfile.ZipFile('../snow-site.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(pathlib.Path('.').iterdir()): z.write(f)")
ls -la $OUT build/snow-site.zip
