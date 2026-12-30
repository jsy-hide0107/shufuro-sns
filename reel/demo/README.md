# 시연 영상 틀 (수·토)

회차 JSON 하나로 시연 영상을 만든다. 1080x1920, 30fps. 기준은 `strategy/build_with_users.md`.

```
cd reel/tier
python3 fetch_sounds.py <sounds>                                             # 실제 BGM·효과음. 저장소에 올리지 말 것
python3 gen_voice.py ../demo/episodes/dMMDD_x.json <work> preset:ono_anna    # 문장별 wav
python3 check_voice.py <work>                                                # 받아쓰기 확인
cd ../demo
python3 make_demo.py episodes/dMMDD_x.json <work> --stills                   # <work>/sheet.jpg 를 눈으로 확인
python3 make_demo.py episodes/dMMDD_x.json <work> <sounds>                   # <work>/<out>.mp4 (--audio-only = 소리만 다시)
```
설치: `pip install --break-system-packages qwen-tts faster-whisper soundfile`. playwright 와 Chrome 은 이미 있다. 렌더는 1분 안팎.
문장을 고치면 `<work>/lines/<id>.wav` 를 지우고 다시. 앞에 「ふぅ」「えー」 같은 숨소리가 붙으면 `SEED=23 python3 gen_voice.py …` 처럼 SEED 를 바꾼다.
게시할 때만 완성본을 `media/` 에 넣는다. 게시하지 않는 시안은 저장소에 넣지 않는다.

## 회차 JSON
- `lines[]`: 문장 하나 = 장면 하나. `tts` 읽는 글, `cap` 자막(HTML, `<b>` 는 강조색), `hold` 문장 뒤 여백(초), `scene` 은 아래 여섯 가지. 순서는 hook → type → chat(여러 개) → stuck → result → cta
  - `hook` 같은 질문(`word`)이 커지며 세 번 나오고 굳는다. 0초 화면이 표지가 된다
  - `type` 답(`text` 두 줄)이 글로 쳐지고, 다음 chat 의 첫 말풍선으로 들어간다. 그래서 `chat[0]` 은 `who:"me"` 이고 같은 글이어야 한다
  - `chat` 대화. `chat[]` 의 `line` + `at`(초)에 말풍선이 나온다. `<m>말</m>` 에 `mark`(초)에 노란 밑줄이 그어지고, 그 말이 다음 질문 위로 옮겨 간다. 질문(`q`) 바로 앞은 반드시 `<m>` 이 있는 `me`
  - `stuck` 마지막 질문과 빈 입력창만 남기고 어두워진다. 음악도 빠진다
  - `result` `result{good, fix, quote, button}` 을 보여 준다
  - `cta` 화면이 작아지고 신청 안내. `sub` 는 그 아래 한 줄
- `mock: true` 면 앱 화면이 있는 동안 「開発中の画面イメージ」를 띄운다. 실제 화면 녹화로 바꾼 회차만 false
- 말풍선 글은 한 줄 13자, 자막은 한 줄 12자까지. 넘치면 콘솔에 `넘침` 이 찍힌다

## 규칙
- 안전 영역: 글자는 x 40~918, y 130~1536 안. 아래는 키보드라 가려도 된다
- 점수는 이 틀에 없다. 넣는다면 실제로 나온 점수와 「練習の答え方の点数です。合否を示すものではありません」을 같은 화면에
- 화면 말은 앱의 모의면접(shufuro 저장소 `src/screens/MockInterviewScreen.js`, 브랜치 `track-b/design-foundation`)의 「模擬面接」「次に直す一つ」「この質問をもう一度練習」를 따랐다. 말풍선 대화 모양은 시안이고 실제 앱과 다르다
