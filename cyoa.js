/* 시나리오 데이터. 이 파일만 바꾸면 다른 CYOA가 된다.
   points : start = 시작 점수. 0 아래로는 못 내려간다.
   row    : max = 고를 수 있는 개수(1이면 갈아타기, 생략하면 무제한), req = 줄이 보이는 조건
   choice : cost = 양수면 지불, 음수면 획득 / max = 중복 선택 횟수(기본 1) / img = 그림 경로
   req    : 전부 만족해야 함. 'id' 필요, '!id' 양립 불가, ['a','b'] 둘 중 하나 */
const CYOA = {
  id: 'overpaint-sample',
  title: '덧칠된 세계',
  img: 'img/hero.webp',
  intro: '그리다 만 그림 속에 떨어졌습니다. 화가는 없고, 붓은 당신 손에 있습니다.\n남은 물감으로 살 자리를 칠하세요. 칠하지 않은 곳은 연필선뿐이라 밟으면 빠집니다.',
  points: [
    { id: 'paint', name: '물감', start: 20 },
    { id: 'nerve', name: '배짱', start: 3 },
  ],
  rows: [
    { title: '떨어진 곳', max: 1, text: '첫 발을 딛는 그림입니다.', choices: [
      { id: 'harbor', title: '비 오는 항구', img: 'img/harbor.webp', text: '화면의 절반이 회색입니다. 아무도 당신에게 관심이 없고, 그게 이곳의 장점입니다.' },
      { id: 'attic', title: '화가의 다락방', img: 'img/attic.webp', cost: { paint: 4 }, text: '그리다 만 그림이 수십 점. 주인은 3년째 잠깐 외출 중입니다.' },
      { id: 'forest', title: '밤만 있는 숲', img: 'img/forest.webp', cost: { paint: -3 }, text: '해는 스케치 단계에서 잘렸습니다. 미안했는지 물감을 조금 더 줍니다.' },
    ] },
    { title: '도구', text: '손에 쥐는 만큼 할 수 있는 일이 늘어납니다.', choices: [
      { id: 'coat', title: '덧칠', max: 3, cost: { paint: 3 }, text: '상처든 벽이든 한 겹 덮습니다. 겹칠수록 두꺼워지고, 밑에 뭐가 있었는지는 잊게 됩니다.' },
      { id: 'knife', title: '팔레트 나이프', cost: { paint: 5 }, text: '칠한 것을 긁어냅니다. 사람도 칠한 것입니다.' },
      { id: 'eraser', title: '지우개', cost: { paint: 6 }, req: ['!ink'], text: '하루에 선 하나를 없던 일로 만듭니다.' },
      { id: 'ink', title: '먹물', cost: { paint: 4 }, text: '그은 선은 영원히 남습니다. 잘못 그은 선도요.' },
    ] },
    { title: '기법', text: '몇 가지는 맞는 도구가 있어야 합니다.', choices: [
      { id: 'face', title: '얼굴 고쳐 그리기', cost: { paint: 5 }, req: ['knife'], text: '긁어내고 다시 그리면 다른 사람입니다. 원본은 보관되지 않습니다.' },
      { id: 'door', title: '문 그리기', cost: { paint: 6 }, req: [['ink', 'coat']], text: '그린 문은 열립니다. 어디로 열리는지는 열어 봐야 압니다.' },
      { id: 'flat', title: '원근 무시', cost: { paint: 4 }, text: '멀리 있는 것을 그냥 집습니다. 산은 생각보다 무겁습니다.' },
    ] },
    { title: '동행', max: 2, text: '혼자 걷기에는 여백이 넓습니다.', choices: [
      { id: 'cat', title: '덜 그린 고양이', img: 'img/cat.webp', cost: { paint: 3 }, text: '뒷다리가 아직 연필선입니다. 본인은 모르는 눈치입니다.' },
      { id: 'critic', title: '평론가', cost: { paint: -2 }, text: '당신이 뭘 하든 한마디 합니다. 위로금으로 물감이 나옵니다.' },
      { id: 'painter', title: '다락방 주인', cost: { paint: 6 }, req: ['attic'], text: '돌아왔습니다. 이 그림을 왜 그만뒀는지는 말하지 않습니다.' },
    ] },
    { title: '하자', text: '배짱을 걸고 물감을 받습니다.', choices: [
      { id: 'wet', title: '마르지 않음', cost: { paint: -4, nerve: 1 }, text: '만지는 것마다 당신 색이 묻습니다. 숨는 건 포기하세요.' },
      { id: 'gray', title: '회색 눈', cost: { paint: -7, nerve: 2 }, text: '색이 전부 회색으로 보입니다. 물감을 고르는 일이 도박이 됩니다.' },
      { id: 'frame', title: '액자 공포증', cost: { paint: -3, nerve: 1 }, text: '네모난 테두리를 못 지나갑니다. 문도 네모납니다.' },
    ] },
    { title: '문 너머', max: 1, req: ['door'], text: '문을 그렸으니 손잡이도 돌려야 합니다.', choices: [
      { id: 'home', title: '원래 세계', text: '돌아갑니다. 손톱 밑에 낀 물감은 안 지워집니다.' },
      { id: 'gallery', title: '전시실', cost: { paint: 2 }, text: '액자 밖입니다. 관람객이 당신을 보고 제목을 찾습니다.' },
      { id: 'stay', title: '열어만 둔다', cost: { nerve: 1 }, text: '나가지 않습니다. 대신 이제부터는 뭐가 들어올지 모릅니다.' },
    ] },
  ],
};

if (typeof module !== 'undefined') module.exports = CYOA;
