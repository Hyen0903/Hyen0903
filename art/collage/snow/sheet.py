"""조합표 검사와 그림표. python sheet.py <원화 폴더> <글꼴.ttf> <내보낼 폴더>   (인자 없이 부르면 검사만)"""
import sys, pathlib, collections, urllib.request

HERE = pathlib.Path(__file__).parent
KIND = {"흔들기": "#3f6f9f", "빛": "#b07a1c", "움직임": "#3f7f62", "합체": "#7a5a9a", "이별": "#a3473f", "열쇠": "#8a6a2f", "단서": "#5b6470", "지킴": "#2f6f74"}
S3 = "https://smithsonian-open-access.s3-us-west-2.amazonaws.com/media/"


def load():
    mats = {l.split("|")[1]: l.split("|") for l in (HERE / "materials.txt").read_text("utf8").splitlines()}
    combos, part = [], ""
    for l in (HERE / "../../../godot/snow/scenario/combos.txt").read_text("utf8").splitlines():
        if l.startswith("["):
            part = l.strip("[]")
        elif l and l[0] != "#":
            need, name, kind, room, heart, say, *_ = l.split(" | ")
            need = need.split(" + ")
            combos.append(dict(part=part, need=[n.lstrip("-") for n in need], gone=[n[1:] for n in need if n[0] == "-"],
                               name=name, kind=kind, room=int(room), heart=int(heart), say=say))
    return mats, combos


def check(mats, combos):
    made = [c["name"] for c in combos]
    used = {n for c in combos for n in c["need"]}
    assert not set(mats) - used, f"조합이 없는 재료: {set(mats) - used}"
    assert not used - set(mats) - set(made), f"없는 재료: {used - set(mats) - set(made)}"
    twice = [n for n, k in collections.Counter(made + list(mats)).items() if k > 1]
    assert not twice, f"이름이 겹침: {twice}"
    twice = [n for n, k in collections.Counter(frozenset(c["need"]) for c in combos).items() if k > 1]
    assert not twice, f"같은 조합이 둘: {twice}"
    for i, c in enumerate(combos):
        assert c["kind"] in KIND, c
        assert all(n in mats or n in made[:i] for n in c["need"]), f"아직 없는 결과를 씀: {c}"
        assert bool(c["gone"]) or c["kind"] not in ("합체", "이별"), f"빠지는 재료 표시가 없음: {c}"
        assert c["kind"] != "이별" or (c["room"] > 0 > c["heart"]), f"이별은 공간을 얻고 동심을 잃는다: {c}"
    return used


def draw(mats, combos, src, font, out):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    f = {n: ImageFont.truetype(font, n) for n in (24, 28, 38, 54)}
    of = {c["name"]: c for c in combos}

    def art(name, w, h):
        if name in of:  # 조합으로 생긴 것은 두 재료를 반씩
            a, b = of[name]["need"][:2]
            im = art(a, w, h)
            im.paste(art(b, w, h).crop((w // 2, 0, w, h)), (w // 2, 0))
            return im
        _, _, _, i, box, *flag = mats[name]
        i = f"CHSDM-{i[2:]}-000001" if i[:2] == "C:" else i
        p = src / f"{i}.jpg"
        if not p.exists():
            urllib.request.urlretrieve(f"https://storage.googleapis.com/gcs-public-data--met/{i[1:]}/0.jpg" if i[0] == "M" else
                                       S3 + ("saam/" if i[0] == "S" else "chsdm/") + i + ".jpg", p)
        im = Image.open(p)
        im.draft("RGB", (1200, 1200))
        im = im.convert("RGB")
        if box:
            im = im.crop([int(float(v) * im.size[k % 2]) for k, v in enumerate(box.split(","))])
        if flag and "+" in flag[0]:  # 원화가 어두운 것
            im = im.point(lambda v: min(255, int(255 * (v / 255) ** .72 * 1.35)))
        if im.width > im.height * .95:
            return ImageOps.fit(im, (w, h), centering=(.5, .4))
        edge = im.resize((9, 9)).crop((0, 0, 1, 9)).resize((1, 1), Image.BOX).getpixel((0, 0))  # 세로로 긴 그림은 자르지 않고 통째로
        return ImageOps.pad(im, (w, h), color=edge)

    def wrap(text, font, w):
        lines = [""]
        for word in text.split():
            if font.getlength(lines[-1] + " " + word) > w:
                lines.append("")
            lines[-1] = (lines[-1] + " " + word).strip()
        return lines

    H = 196
    for k, parts in enumerate((["눈과 얼음"], ["하늘", "물과 배"], ["나무와 꽃"], ["탈것과 동물"], ["집 안"], ["세트"]), 1):
        cs = [c for c in combos if c["part"] in parts]
        cols = 1 if parts == ["세트"] else 2
        W = 1600 // cols
        im = Image.new("RGB", (1620, -(-len(cs) // cols) * H + 100), "#f3ecde")
        d = ImageDraw.Draw(im)
        d.text((24, 16), "조합  " + ", ".join(parts), font=f[54], fill="#34303c")
        for j, c in enumerate(cs):
            x, y = 20 + j % cols * W, 96 + j // cols * H
            w, h = 166, 126
            for q, name in enumerate(c["need"]):
                tx, ty = x + q * 182, y
                im.paste(art(name, w, h), (tx, ty))
                d.rectangle((tx, ty, tx + w - 1, ty + h - 1), outline="#a3473f" if name in c["gone"] else "#786c60", width=4 if name in c["gone"] else 2)
                d.text((tx + 2, ty + h + 1), name, font=f[24], fill="#6e6256")
            tx = x + (366 if cols == 2 else 740)
            d.text((tx, y - 6), c["name"], font=f[38], fill="#28242e")
            t = c["kind"]
            tw = f[28].getlength(t)
            d.rounded_rectangle((tx, y + 42, tx + tw + 20, y + 76), 8, fill=KIND[t])
            d.text((tx + 10, y + 42), t, font=f[28], fill="white")
            d.text((tx + tw + 34, y + 42), "   ".join(f"{p} {v:+d}" for p, v in (("공간", c["room"]), ("동심", c["heart"])) if v), font=f[28], fill="#28242e")
            for r, line in enumerate(wrap(c["say"], f[28], x + W - tx - 30)):
                d.text((tx, y + 82 + r * 32), line, font=f[28], fill="#4a4450")
        im.save(out / f"조합-{k}.jpg", quality=88)


if __name__ == "__main__":
    mats, combos = load()
    check(mats, combos)
    print(f"재료 {len(mats)}, 조합 {len(combos)}", dict(collections.Counter(c["kind"] for c in combos)))
    if len(sys.argv) == 4:
        draw(mats, combos, pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]))
