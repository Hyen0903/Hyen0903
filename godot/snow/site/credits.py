"""출처 페이지와 글꼴 조각을 만든다. python credits.py  (fonttools, brotli 필요). materials.txt나 글을 고치면 다시 돌린다"""
import html, pathlib, re, subprocess
HERE = pathlib.Path(__file__).parent; ROOT = HERE.parents[2]; E = html.escape
rows = [l.split('|') for l in (ROOT / 'art/collage/snow/materials.txt').read_text().splitlines() if l.strip()]
def place(i):
    if re.fullmatch(r'M\d+', i): return f'<a href="https://www.metmuseum.org/art/collection/search/{i[1:]}">메트로폴리탄 미술관 {i[1:]}</a>'
    if i.startswith('SAAM-'): return '스미스소니언 미국미술관 ' + E(re.sub(r'_\d.*', '', i[5:]))
    return '쿠퍼 휴잇 디자인 박물관 ' + E(re.sub(r'^(CHSDM-|C:)', '', i))
table = '\n'.join(f'<tr><td>{E(r[1])}</td><td>{E(r[2])}</td><td>{place(r[3])}</td></tr>' for r in rows)
page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>빈 스노볼 - 출처</title>
<link rel="icon" href="icon.png">
<style>
@font-face {{ font-family: Gaegu; src: url(gaegu.woff2) format("woff2"); font-display: swap }}
body {{ margin: 0; background: #1c2c47; font: 20px/1.6 Gaegu, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; color: #2f3a3d; word-break: keep-all; word-spacing: -.15em }}
main {{ max-width: 860px; margin: 24px auto; padding: 32px max(20px, 4vw); background: #f3ecdc }}
h1 {{ font-size: 40px; line-height: 1.1; margin: 0 0 12px }} h2 {{ font-size: 28px; margin: 32px 0 8px }} a {{ color: #2f4a78 }}
table {{ width: 100%; border-collapse: collapse }} th, td {{ text-align: left; vertical-align: top; padding: 5px 10px 5px 0; border-bottom: 1px solid #d8ceb8; overflow-wrap: anywhere }}
</style>
</head>
<body>
<main>
<p><a href="./">빈 스노볼로 돌아가기</a></p>
<h1>그림, 글꼴, 소리의 출처</h1>
<p>재료 그림은 아래 미술관들이 누구나 쓸 수 있게(CC0) 공개한 소장품 사진에서 오려 냈습니다. 미술관은 이 놀이와 관계가 없고, 이 놀이를 보증하지도 않습니다. 오리고 색을 바꾼 것은 이쪽에서 한 일입니다.</p>
<h2>놀이</h2>
<p>고도 엔진(MIT)으로 만들었습니다. 엔진과 그 안에 든 부품들의 라이선스 전문은 <a href="licenses.txt">licenses.txt</a>에 있습니다.</p>
<h2>글꼴</h2>
<p>개구(Gaegu). Copyright 2018 The Gaegu Project Authors. SIL Open Font License 1.1. 전문은 <a href="gaegu-LICENSE.txt">gaegu-LICENSE.txt</a>에 있습니다.</p>
<h2>소리</h2>
<p>곡은 "고요한 밤"(그루버, 1818)입니다. 악기 소리는 MuseScore General 사운드폰트(S. Christian Collins 외, MIT)로 연주해 녹음했습니다. 나머지 효과음은 코드로 만들었습니다.</p>
<h2>그림 {len(rows)}점</h2>
<p>눈사람, 이글루, 발자국처럼 원화에 없는 것은 위 그림들의 색과 결을 가져와 코드로 그렸습니다.</p>
<table>
<tr><th>재료</th><th>그린 사람</th><th>소장처와 번호</th></tr>
{table}
</table>
</main>
</body>
</html>
'''
(HERE / 'credits.html').write_text(page)
used = ''.join(sorted(set(re.sub(r'<style>.*?</style>|<script>.*?</script>', '', page + (HERE / 'shell.html').read_text(), flags=re.S) + ''.join(re.findall(r"'[^'\n]*'|`[^`]*`", (HERE / 'shell.html').read_text())))))
subprocess.run(['pyftsubset', ROOT / 'godot/ui/gaegu-korean.ttf', f'--text={used}', '--flavor=woff2', f'--output-file={HERE / "gaegu.woff2"}'], check=True)
