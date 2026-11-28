# 만들어진 영어

영어 단어를 눌러 발음을 듣고, 뜻을 가려서 스스로 확인하는 학습 페이지예요. 서버 없이 파일만으로 동작해서 GitHub Pages에 그대로 올릴 수 있어요.

## GitHub Pages로 올리기

1. GitHub에서 새 저장소를 만들어요 (예: `english-book`).
2. 이 폴더 안의 파일을 전부 저장소 맨 위에 올려요 (`index.html`, `assets`, `data`, `tools`, `.nojekyll`).
3. 저장소의 Settings > Pages에서 Source를 "Deploy from a branch"로 고르고, Branch를 `main`, 폴더를 `/ (root)`로 정해요.
4. 1~2분 뒤 `https://내아이디.github.io/english-book/` 주소로 열려요.

주의: 무료 GitHub 계정에서는 Pages 사이트가 누구에게나 공개돼요. 책 전체 내용이 들어 있으니, 출판 전이라면 공개 범위를 먼저 정하세요.

## 내 컴퓨터에서 미리 보기

폴더에서 `python3 -m http.server 8000`을 실행하고 브라우저로 `http://localhost:8000`을 열어요. `index.html`을 더블클릭해서 열어도 돼요.

## 쓰는 법

- 단어를 누르면 발음이 나와요. 원하면 "마우스 올리면 읽기"를 켜세요. 켠 뒤에는 단어 위에 마우스를 올리기만 해도 읽어요.
- 소리 없이 보고 싶으면 "소리"를 끄세요. 스피커 아이콘과 읽기 관련 설정(마우스 올리면 읽기, 읽는 속도, 목소리)이 사라지고, 단어를 눌러도 읽지 않아요. 설정은 이 브라우저에 저장돼요.
- "뜻 가리기"를 켜면 뜻이 화면에서 완전히 사라지고 상자도 작아져요. 단어나 문장을 두 번 누르면(키보드는 단어에 포커스를 두고 V) 그 뜻만 다시 나타나요.
- 단어 오른쪽 위의 체크를 누르면 아는 단어로 표시돼요. "아는 단어 숨기기"를 켜면 모르는 단어만 남아요. 표시는 이 브라우저에 저장돼요.
- 목차 맨 끝 "차민호 작가의 책"에서 작가의 다른 책을 교보문고 링크로 볼 수 있어요.
- 화면 오른쪽(좁은 화면에서는 본문 아래)에 신티에스 브랜드(마미룸, 신즈, NSR, 울프라운치) 로고가 있어요. 누르면 각 브랜드 사이트가 새 창에서 열려요.
- 맨 위 검색창에서 영어 철자나 우리말 뜻으로 찾을 수 있어요. `/` 키를 누르면 검색창으로 이동해요.

발음은 브라우저에 들어 있는 영어 목소리(Web Speech API)를 써요. Chrome과 Edge에서 소리가 가장 좋고, 소리 파일이 따로 없어서 용량이 늘지 않아요.

## 원고를 고친 뒤 다시 만들기

Word 파일을 고친 다음 아래 명령으로 `data/book.js`를 새로 만들어요. python-docx가 필요해요 (`pip install python-docx`).

```
python3 tools/convert.py "만들어_진_영어.docx" tools/book.original.js
python3 tools/apply_fixes.py data/book.js 수정_기록.md
python3 tools/find_gaps.py "만들어_진_영어.docx" 원고_확인_필요.md
```

`convert.py`의 결과는 손대지 않은 원고(`tools/book.original.js`)예요. `apply_fixes.py`는 거기에 `tools/fixes.py`의 수정(빠진 "영어"·"뜻" 채우기, 소제목·목록 정리 등)을 더해 `data/book.js`를 만들고, 바뀐 곳을 `수정_기록.md`에 적어요. 몇 번을 실행해도 결과가 같고, `--revert`를 붙이면 수정 전 원고로 되돌려요. 수정 하나만 되돌리려면 `tools/fixes.py`에서 그 줄을 지우고 다시 실행하세요. 수정 전에 어디가 문제인지는 `analysis.md`에 정리해 두었어요.

세 번째 명령은 조사만 홀로 남은 문장(글자가 빠진 것으로 보이는 곳)을 찾아 줘요.

책 제목은 `data/book.js`를 만들 때 `tools/convert.py` 맨 아래의 `'title'` 값에서 바꿀 수 있고, 화면 위쪽 이름은 `index.html`의 `brand`에서 바꿔요.

## 저작권

© 차민호. All rights reserved. 이 저장소가 공개되어 있어도 책 내용과 코드를 저자의 허락 없이 복제, 배포, 상업적으로 이용할 수 없어요. 자세한 내용은 [LICENSE](LICENSE)를 보세요. 브랜드 로고는 각 회사의 상표예요.
