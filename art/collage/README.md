# 그림 만들기

메트로폴리탄 미술관이 공개한 옛 그림을 밤 색으로 바꾸고 오려 붙여 `godot/art/`와 `godot/layers/`를 만듭니다.

```sh
mkdir -p src && cd src
for i in 45434 333818 336318 336327 337497 435809 435868 435904 436524 436528 436529 436530 436532 436533 436535 436536 436545 437098 437104 437106 437107 437108 437109 437110 437111 437112 437113 437115 437121 437122 437123 437124 437125 437126 437127 437128 437129 437130 437131 437133 437135 437136 437137 437138 437654 437984 437998 438008 438144 441933 459123; do
  curl -sfo $i.jpg https://storage.googleapis.com/gcs-public-data--met/$i/0.jpg
done
cd .. && pip install numpy pillow opencv-python-headless
python cuts.py                       # 인물과 사물 오리기 → cutout/
python layers.py ../../godot         # 전부 다시 만들기
python layers.py ../../godot cat     # 하나만
```

그림 하나를 더하려면 `layers.py`에 선택지 id와 같은 이름의 함수를 만들고 `@layer`를 붙입니다. (이미 있는 함수와 겹치면 `ink_`처럼 밑줄을 붙임)

2장과 3장은 배경이 명화 한 점(`bg.py`의 `ROOMS`)이고, 건드린 데만 원래 낮 색으로 깨어납니다(`layers.py`의 `spot`). 가져간 데는 `gone=True`로 연필선만 남깁니다.

모든 그림은 마지막에 `kit.py`의 `pigment`를 지납니다. 파랑과 노랑의 색상과 채도를 고흐 원화 쪽으로 당기고, 밤에 혼자 뜨는 흰색을 누릅니다. 색감이 마음에 안 들면 여기 숫자만 바꾸면 전부 같이 바뀝니다.

모네 버전은 같은 스크립트에 `STYLE=monet`을 붙여 만듭니다. `monet.py`가 밤 대신 안개를 씌우고, 모네 그림에서 빛을 빌려 오고, 짧은 붓질로 다시 칠합니다. 그림 폴더(`art`, `layers`)가 미리 있어야 합니다.

    mkdir -p ../../godot/monet/art ../../godot/monet/layers
    STYLE=monet python layers.py ../../godot/monet

"안개 탓"의 그림은 `fog.py`가 따로 만듭니다. 모네 원화를 색 그대로 쓰고, 인물과 사물만 오려 옮깁니다. 배경은 `PLACE`, 오릴 것은 `CUT`, 배경마다 물건 놓는 자리와 그림자 방향은 `STAGE`에 있습니다. 오린 것은 `set_down`이 배경마다 다시 그립니다. 원근에 맞춰 키를 정하고, 밝기와 색을 그 그림에 맞추고, 그림자를 바닥에 눕히고, 같은 붓질로 덧칠합니다. 배경과 상관없는 그림은 `@layer`, 배경마다 다른 그림은 `@shared(*배경들)`을 붙입니다.

    mkdir -p ../../godot/fog/art ../../godot/fog/ui
    python fog.py ../../godot/fog

다락방 배경의 빈 방(`room.webp`)은 `bg.py`의 `room()`을 `../strokes.py`로 다시 그린 것입니다.

작품 제목과 작가: `https://www.metmuseum.org/art/collection/search/<번호>`

## 스노볼 (`snow/`)

`snow/materials.txt`가 재료 목록입니다. `id|이름|화가|그림 번호|자를 자리|표시` (`M`은 메트로폴리탄, `SAAM`과 `C:`는 스미스소니언). 조합표는 게임과 같은 파일(`../../godot/snow/scenario/combos.txt`)을 씁니다.

`src/`(원화)와 `isnet.onnx`(배경 지우는 모델, npm `@imgly/background-removal-node@1.4.5` 안의 medium)가 있는 폴더에서 실행합니다. pip로 `onnxruntime`이 더 필요합니다.

    python snow/sheet.py src 글꼴.ttf out          # 재료와 조합표 검사, 그림표 만들기 (없는 원화는 받아 옴)
    python snow/cut.py ../../godot/snow [id ...]   # 재료를 오려 items/와 thumbs/에 넣는다. id를 안 쓰면 전부
    # 하늘과 먼 풍경은 snow/scenes.py가 층으로 나눈다: 하늘 그림은 하늘만, 먼 풍경은 제 하늘을 지우고 윤곽만
    python snow/cut.py ../../godot/snow extras     # 눈사람, 이글루, 빈 방, 받침대처럼 원화에 없는 것
    python snow/sounds.py ../../godot/snow/sounds  # 효과음 (ffmpeg 필요)
