#!/bin/bash
# 어디에나 올릴 수 있는 웹사이트 묶음 build/snow-site.zip을 만든다
#   bash snow/site/build.sh [사이트 주소]   (주소를 적으면 링크를 붙였을 때 뜨는 그림이 그 주소를 가리킨다)
#   GODOT=고도 실행 파일, SLIM=가벼운 엔진(index.js, index.wasm.gz, worklet)이 든 폴더. 둘 다 없어도 된다
set -e
cd "$(dirname "$0")/../.."
OUT=build/snow-site; mkdir -p $OUT; touch build/.gdignore  # 만든 것이 다시 게임에 들어가지 않게
${GODOT:-godot} --headless --path . --export-release "Web 빈 스노볼" $OUT/index.html
if [ "$SLIM" ]; then
	cp "$SLIM"/index.js "$SLIM"/index.wasm.gz "$SLIM"/*.worklet.js $OUT/
	sed -i -E "s/\"index.wasm\":[0-9]+/\"index.wasm\":$(gzip -dc $OUT/index.wasm.gz | wc -c)/" $OUT/index.html
else
	gzip -9 -k -f $OUT/index.wasm
fi
cp snow/site/{cover.webp,icon.png,og.jpg,gaegu.woff2,credits.html,licenses.txt} ui/gaegu-LICENSE.txt $OUT/
[ -z "$1" ] || sed -i "s|content=\"og.jpg\"|content=\"${1%/}/og.jpg\"|" $OUT/index.html
# 넣을 것을 이름으로 적는다. 폴더에 남은 찌꺼기나 남의 노래, 압축 안 한 엔진(30MB. 25MB까지만 받는 곳이 있다)은 안 들어간다
(cd $OUT && python3 -c "
import zipfile
with zipfile.ZipFile('../snow-site.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in 'index.html index.js index.pck index.wasm.gz index.audio.worklet.js index.audio.position.worklet.js cover.webp icon.png og.jpg gaegu.woff2 credits.html licenses.txt gaegu-LICENSE.txt'.split(): z.write(f)
    z.writestr('.nojekyll', '')  # GitHub Pages가 파일을 건드리지 않게
")
unzip -l build/snow-site.zip
