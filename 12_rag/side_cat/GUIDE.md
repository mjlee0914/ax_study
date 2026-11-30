# 🐱 Mood Cat: 기분을 입력하면 고양이 밈이 나오는 생성기

> "시험 망했어 ㅠㅠ" → 😿 슬픈 고양이 GIF + "괜찮아, 나도 츄르 놓쳤어"
> 목표: 11/20 수업 내용(Runnable, LCEL, `@chain`, `assign`, `retry`/`fallbacks`)을 직접 써 보면서 복습하기

- 이 가이드에는 **정답 코드가 없어요.** 방향, 힌트, 체크리스트만 있어요.
- 한 단계를 끝내고 체크리스트를 다 통과하면 다음 단계로 넘어가세요.
- 막히면 "어느 단계, 무엇을 하려다, 어떤 에러" 형식으로 질문하기

---

## 🧠 전체 구조 (먼저 그림으로 이해하기)

```
입력: "시험 망했어 ㅠㅠ"
   │
   ▼
[감정 분류]  자유 문장 → 정해진 감정 라벨 하나 ("sad")      ← LLM이 하는 일
   │
   ▼
[캡션 생성]  고양이 말투 한 줄 ("괜찮아, 나도 츄르 놓쳤어")   ← LLM이 하는 일
   │
   ▼
[GIF 검색]   "sad cat"으로 GIPHY 검색 → GIF 주소 하나       ← 그냥 API 호출 (LLM 아님)
   │
   ▼
출력: {text, mood, caption, image_url}
```

핵심 아이디어: **LLM은 "분류기"로만 쓰고, 사진은 정해진 곳에서 가져온다.**
LLM에게 사진을 직접 만들게 하지 않고, 감정 라벨만 고르게 하는 거예요. 그래서 결과가 안정적이고 비용도 적게 들어요.

---

## 🖼️ 고양이 사진 출처: 두 군데를 나눠서 씀

```
Python 실습 (0~5단계)  → GIPHY  (키는 .env에)          ← 다양하고 진짜 밈다움
블로그 JS (6단계)     → cataas (키 필요 없음)          ← 키 노출 걱정 없음
                      + 4단계에서 GIPHY가 죽었을 때 대타
```

### ① GIPHY (메인, Python 실습용)

- 밈 GIF가 아주 많고, **검색어로** 찾음 → `"sad cat"`, `"sleepy cat"`, `"hangry cat"`…
- **API 키 필요** (무료 발급). 11/20 확인 결과 키 없이 요청하면 `401 Unauthorized`
- 검색 API (공식 문서에서 파라미터 확인하기)

| 항목 | 값 |
|---|---|
| 주소 | `https://api.giphy.com/v1/gifs/search` |
| 주요 파라미터 | `api_key`, `q`(검색어), `limit`(개수), `rating`(`g` = 전체 이용가 추천) |
| 응답 | JSON. `data` 리스트 안에 GIF 정보들이 있음 → GIF 주소가 **어느 key 안에 있는지 직접 찾아보기** |

⚠️ 키 발급 시 [developers.giphy.com](https://developers.giphy.com)에서 **요청 한도와 이용 약관(출처 표시 등)** 직접 읽어 보기 (아직 확인 안 한 부분)

### ② cataas.com (Cat as a Service, 보조 / 블로그용)

무료이고 API 키가 필요 없어요. 11/20에 직접 요청해서 확인한 내용이에요.

| 주소 | 결과 |
|---|---|
| `https://cataas.com/cat/happy` | `happy` 태그가 붙은 랜덤 고양이 사진 |
| `https://cataas.com/cat/sad/says/hi` | 사진 위에 "hi" 글자를 얹은 사진 |
| `https://cataas.com/cat/happy?json=true` | 사진 대신 정보(JSON) |
| `https://cataas.com/api/tags` | 사용 가능한 태그 전체 목록 |

**확인된 감정 태그 13개:**
`happy` `sad` `angry` `sleepy` `tired` `bored` `scared` `excited` `confused` `hungry` `love` `cute` `grumpy`

→ 이 중 **5~7개만 골라서** 우리 앱의 감정 라벨로 쓰기 (너무 많으면 분류가 헷갈려요)

⚠️ 주의
- 외부 무료 서비스라 언젠가 느려지거나 멈출 수 있음 → 4단계에서 대비책 만들기
- 태그는 사람들이 붙인 거라 `sad` 고양이가 별로 안 슬퍼 보일 수도 있음 😼
- `/says/` 뒤의 **한글은 깨질 수 있음** (사진 폰트 문제) → 직접 실험해 보기. 안 되면 캡션은 사진 밖에 따로 표시하기

---

## 📋 전체 로드맵

| 단계 | 만들 것 | 연습하는 개념 | 예상 시간 |
|---|---|---|---|
| 0 | 환경 준비 + GIPHY 키 발급 | venv, `.env` | 15분 |
| 1 | 키워드 감정 분류기 (LLM 없음) | `@chain`, `invoke`, `batch` | 20분 |
| 2 | LLM 감정 분류기 | `prompt \| llm \| parser` | 30분 |
| 3 | 감정 + 캡션 + GIPHY GIF를 dict 하나로 | `RunnablePassthrough.assign()`, `requests` | 40분 |
| 4 | LLM이 죽으면 키워드 분류기, GIPHY가 죽으면 cataas가 대타 | `.with_retry()`, `.with_fallbacks()` | 25분 |
| 5 *(선택)* | 캡션이 한 글자씩 나오게 | `.stream()` | 15분 |
| 6 *(선택)* | 블로그(Chirpy)에 iframe으로 올리기 | HTML/JS, Jekyll | 40분 |
| 7 | TIL 작성 | 정리 | 20분 |

---

## 0단계. 환경 준비

### 할 일
- [ ] `12_rag/side_cat/` 폴더 안에서 작업하기
- [ ] 가상환경 확인: `ax_study/.venv`를 그대로 사용 (이미 `langchain_core`, `langchain_openai`, `python-dotenv`가 설치되어 있음)
- [ ] VS Code에서 Python 인터프리터가 `.venv`로 잡혀 있는지 확인 (오른쪽 아래 상태바)
- [ ] OpenAI API 키: `12_rag/.env`에 이미 있음 → 코드에서 `load_dotenv()`로 불러오기
- [ ] **GIPHY API 키 발급**: [developers.giphy.com](https://developers.giphy.com) → 가입 → Create an App → **API** 선택 (SDK 아님)
- [ ] 발급받은 키를 `12_rag/.env`에 한 줄 추가: `GIPHY_API_KEY=발급받은키`
- [ ] HTTP 요청 라이브러리: `requests`가 `.venv`에 이미 설치되어 있음 (추가 설치 필요 없음)
- [ ] 브라우저에서 `https://cataas.com/cat/happy` 열어 보기 → 고양이가 보이면 OK 🐱 (4단계 대타용)

### 💡 힌트
- 터미널에서 확인: `which python` → 경로에 `.venv`가 들어 있어야 함
- `load_dotenv()`는 기본적으로 **그 코드가 들어 있는 파일의 폴더부터 위쪽으로** `.env`를 찾아감 → `side_cat/`의 파일에서 호출해도 `12_rag/.env`를 찾는지 직접 확인해 보기 (노트북에서는 동작이 다를 수 있음)

### ✅ 체크
- [ ] `import langchain_core`가 에러 없이 실행됨
- [ ] `os.getenv("OPENAI_API_KEY")`와 `os.getenv("GIPHY_API_KEY")`가 둘 다 `None`이 아님 (⚠️ 키 값 자체를 `print`하지 말고 `is not None`만 확인!)
- [ ] 가장 단순한 GIPHY 요청 하나 보내 보기: `requests.get(주소, params={...})` → `status_code`가 `200`인지 확인

### 🚨 보안
- `.env`는 `.gitignore`에 등록되어 있음 → **절대 커밋 금지**
- 키를 코드에 직접 붙여넣지 않기

---

## 1단계. 키워드 감정 분류기 (LLM 없이)

📄 파일: `step1_keyword.py`

### 목표
```
invoke("happy")          → "happy"
invoke("너무 졸려")       → "sleepy"
invoke("asdfgh")         → "confused"   (모르는 입력의 기본값)
batch(["happy", "배고파", "화나"]) → ["happy", "hungry", "angry"]
```

### 먼저 정하기 (코드 짜기 전에!)
- [ ] 쓸 감정 라벨 5~7개 고르기 (위 태그 목록에서)
- [ ] 라벨마다 키워드 목록 정하기 (영어 + 한글)
  - 예: `sleepy` ← "졸려", "잠", "sleepy", "tired"…
- [ ] 아무 키워드도 안 걸리면 어떤 라벨? (기본값)
- [ ] 키워드가 두 개 걸리면? ("졸린데 배고파") → 먼저 걸린 것? 규칙을 정하기

### 💡 힌트
```
라벨 → 키워드 리스트를 dict로 정의
@chain 붙인 함수
  └─ 입력을 소문자로              ← .lower()
  └─ dict를 돌면서 키워드가 들어 있는지 검사   ← for + in
  └─ 걸리면 그 라벨 return, 끝까지 없으면 기본값
```

### ✅ 체크
- [ ] `invoke()` 동작
- [ ] **`batch()`를 직접 만들지 않았는데도 동작함** → 왜 그럴까? (노트의 "Runnable = 공짜 기능" 참고)
- [ ] "시험 망했어"는 잘 분류될까? → 아마 실패할 거예요. **이게 2단계에서 LLM을 쓰는 이유!**

---

## 2단계. LLM 감정 분류기

📄 파일: `step2_llm_mood.py`

### 목표
```
invoke({"text": "시험 망했어 ㅠㅠ"})       → "sad"
invoke({"text": "드디어 금요일이다!!"})   → "excited"
invoke({"text": "회의가 3시간째..."})     → "tired"
```
**반드시 1단계에서 정한 라벨 중 하나만** 나와야 함

### 💡 힌트
- 필요한 3개 블록:
  1. `ChatPromptTemplate.from_messages([...])`
     - system: "너는 감정 분류기야. 아래 라벨 중 **하나만** 소문자로 답해: happy, sad, ..."
     - human: `{text}`
  2. `ChatOpenAI(model=...)`: 모델 이름은 **수업에서 쓴 것** 그대로. 분류니까 `temperature=0` 추천
  3. `StrOutputParser()`
- 이 셋을 `|`로 연결
- 프롬프트의 변수 이름(`{text}`)과 `invoke({...})`의 key가 **같아야** 함

### 🧪 실험
- [ ] LLM이 `"Sad."`처럼 대문자나 마침표를 붙여서 답하면? → 결과 다듬기 단계를 `|`로 하나 더 붙여 보기 (`RunnableLambda` 또는 `@chain`)
- [ ] 라벨 목록에 없는 답이 나오면? → 기본값으로 바꾸는 검사 단계 추가
- [ ] *(도전)* `llm.with_structured_output(...)`과 `Literal["happy", "sad", ...]` 타입을 쓰면 아예 정해진 값만 나오게 강제할 수 있음 → 공식 문서 찾아보기
- [ ] *(도전, GIPHY라서 가능)* 라벨 대신 LLM에게 **GIPHY 검색어 자체**를 만들게 해 보기
  - 예: "월요일 아침 9시 회의" → `"cat dragging itself to work"`
  - 라벨 방식과 비교: 더 웃긴가? 더 불안정한가? (4단계 대타는 어떻게 바뀌어야 할까?)

### ✅ 체크
- [ ] 1단계가 실패한 "시험 망했어"를 LLM은 맞힘
- [ ] 서로 다른 입력 5개를 `batch`로 한 번에 테스트
- [ ] 노트의 `A | B | C` 그림에서 A, B, C(, D)가 각각 무엇인지 말로 설명할 수 있음

---

## 3단계. 감정 + 캡션 + 사진 URL을 dict 하나로

📄 파일: `step3_assign.py`

### 목표
```python
{
  "text": "시험 망했어 ㅠㅠ",                          # 원래 입력 (살아 있어야 함!)
  "mood": "sad",                                      # 2단계 결과
  "caption": "괜찮아, 나도 츄르 놓쳤어",                # LLM이 만든 고양이 말투 한 줄
  "image_url": "https://media.giphy.com/media/..."    # GIPHY에서 찾은 GIF 주소
}
```

### 💡 힌트
- 시작 입력은 dict: `{"text": "..."}`
- `RunnablePassthrough.assign(mood=2단계_체인)` → `mood` 추가
  - 2단계 체인도 Runnable이니까 **그대로 끼워 넣기 가능!**
- `| RunnablePassthrough.assign(caption=캡션_체인)`
  - 캡션 프롬프트에는 `{text}`와 `{mood}`를 **둘 다** 넣기 → 이게 가능한 이유가 바로 assign 덕분
- `| RunnablePassthrough.assign(image_url=GIPHY_검색기)`
  - GIPHY 검색기는 LLM이 아니라 **`@chain`을 붙인 평범한 함수** → 이런 것도 Runnable로 만들어 체인에 끼울 수 있다는 게 포인트!
  - 함수가 하는 일:
    ```
    dict에서 mood 꺼내기
      └─ 검색어 만들기: f"{mood} cat"
      └─ requests.get(검색 주소, params={api_key, q, limit, rating})
      └─ 응답 .json()에서 data 리스트 꺼내기
      └─ 그중 하나 고르기 (항상 첫 번째? 랜덤? ← random.choice)
      └─ 그 안에서 GIF 주소 꺼내서 return
    ```
  - GIF 주소가 JSON의 **어디에** 있는지 모르겠다면 → 응답을 한 번 `print`하거나 `json.dumps(..., indent=2)`로 예쁘게 출력해서 직접 찾기 (`images` 쪽을 살펴보기)
  - `limit`을 1로 하면 매번 같은 GIF → 10~25 정도로 받아서 랜덤으로 고르면 매번 다른 고양이 🐱
- GIF 확인 방법
  - 출력된 URL을 Cmd+클릭해서 브라우저로 열기
  - 노트북이라면 `from IPython.display import Image, display` → `display(Image(url=...))`

### 🧪 실험: 일부러 망가뜨려 보기
- [ ] `assign` 대신 그냥 `|`로만 연결해 보기 → `text`가 사라져서 캡션 프롬프트에서 `KeyError`가 나는지 확인
- [ ] 노트의 "❌ 나쁜 예 / ✅ 좋은 예"와 비교

### ✅ 체크
- [ ] 최종 결과에 `text`, `mood`, `caption`, `image_url` 네 key가 모두 있음
- [ ] URL을 열면 감정에 맞는 고양이 GIF가 나옴 🐱
- [ ] 같은 문장을 3번 넣으면 GIF가 매번 다르게 나옴 (랜덤 선택 확인)
- [ ] 전체 체인을 `batch`로 문장 3개에 돌려 보기 → GIPHY 검색기도 공짜로 batch가 됨

---

## 4단계. 대비책: 누가 죽어도 고양이는 나온다

📄 파일: `step4_resilience.py`

### 목표

| 실패하는 것 | 재시도 | 그래도 실패하면 (대타) |
|---|---|---|
| LLM 감정 분류 | 3번 | **1단계 키워드 분류기** |
| LLM 캡션 생성 | 3번 | 고정 캡션 "...냥? (서버가 낮잠 중)" |
| GIPHY 검색 | 3번 | **cataas 주소** (`https://cataas.com/cat/{mood}`) |

> 💡 1단계에서 만든 걸 버리지 않고 **대타(fallback)로 재활용**하는 거예요. 실무에서도 자주 쓰는 패턴이에요: "똑똑한 방법 → 실패하면 단순한 방법"

### 💡 힌트
- 실패 상황을 일부러 만드는 방법 (아래 중 하나)
  - 일부러 존재하지 않는 모델 이름 넣기
  - GIPHY 키를 일부러 틀리게 넣기 → `401`
  - 항상 `raise ConnectionError(...)`를 던지는 `RunnableLambda` 만들기
- ⚠️ `requests`는 `401`, `500` 같은 에러 응답을 받아도 **예외를 던지지 않음** → 그러면 retry/fallback이 실패를 알아채지 못함!
  - 힌트: `response.raise_for_status()` 찾아보기
  - 검색 결과가 0개(`data`가 빈 리스트)일 때도 실패로 처리해야 할까? 직접 정하기
  - 네트워크가 멈췄을 때 영원히 기다리지 않게 → `requests.get(..., timeout=5)`
- `2단계_체인.with_retry(stop_after_attempt=3).with_fallbacks([1단계_분류기])`
- ⚠️ 입력 모양 맞추기: 2단계 체인은 `{"text": ...}` dict를 받는데 1단계는 문자열을 받음 → 대타에 들어가기 전에 모양을 맞춰 주는 단계가 필요 (힌트: `RunnableLambda(lambda d: d["text"])`를 앞에 붙이기)
- 몇 번 시도했는지 세려면? → 함수 밖에 카운터 변수 두기

### ✅ 체크
- [ ] 실패 함수가 **정확히 3번** 호출됐는지 숫자로 확인
- [ ] LLM이 죽어도 "happy" 같은 쉬운 입력은 여전히 맞게 분류됨 (1단계 덕분)
- [ ] GIPHY 키를 틀리게 넣어도 cataas 고양이가 나옴
- [ ] `with_retry`와 `with_fallbacks`의 **순서를 바꾸면** 어떻게 될지 예측 → 실행해서 확인

---

## 5단계 (선택). 캡션 스트리밍

### 💡 힌트
- 캡션 체인만 따로 `stream`
- `for chunk in caption_chain.stream({...})` + `print(chunk, end="", flush=True)`

### ✅ 체크
- [ ] 캡션이 타자 치듯 나옴
- [ ] 3단계의 dict 체인 전체에 `stream`을 쓰면 무엇이 나오는지 관찰 (문자열 체인과 비교)

---

## 6단계 (선택). Chirpy 블로그에 올리기

> ⚠️ GitHub Pages는 **Python을 실행할 수 없음.** 그래서 블로그용으로는 **1단계(키워드 분류기)를 JS로 다시 짠 버전**을 올림.
> 🖼️ 사진은 GIPHY가 아니라 **cataas** 사용 → API 키가 필요 없어서 JS에서도 안전하게 쓸 수 있음
> 🚨 **OpenAI 키, GIPHY 키를 JS에 넣으면 안 됨** (F12로 누구나 볼 수 있음)

### 할 일
- [ ] 블로그 저장소에 `assets/demos/mood-cat/index.html` 만들기
  - **front matter(`---`)는 넣지 않기** → Jekyll이 그대로 복사함
  - HTML + CSS + JS 한 파일로: 기분 입력창 + 버튼 + `<img>` + 캡션 영역
- [ ] 1단계 Python 로직을 JS로 번역
  - Python `dict` ↔ JS 객체 `{}`
  - Python `"졸려" in s` ↔ JS `s.includes("졸려")`
- [ ] `<img src>`에 cataas URL 넣기
  - 같은 URL이면 브라우저가 캐시해서 사진이 안 바뀔 수 있음 → URL 끝에 `?t=현재시간` 붙이기 (힌트: `Date.now()`)
- [ ] 다크 모드 대응: CSS `@media (prefers-color-scheme: dark)`
- [ ] 포스트 md에 iframe 추가

```html
<iframe src="/assets/demos/mood-cat/index.html"
        width="100%" height="520"
        style="border:0; border-radius:8px;"
        loading="lazy"
        title="Mood Cat"></iframe>
```

### ✅ 체크
- [ ] `bundle exec jekyll s` → `localhost:4000`에서 확인
- [ ] 모바일 크기에서도 사진이 넘치지 않음 (힌트: `img { max-width: 100%; }`)
- [ ] push 후 GitHub **Actions 탭**에서 빌드 성공 확인
- [ ] github.io에서 보임 (github.com 저장소 화면에서는 iframe이 안 보이는 게 정상)

### 🔮 나중에 (완전 선택): LLM + GIPHY 버전 공개

> 오늘은 안 해도 됨. LLM 버전은 **로컬 실행 화면을 GIF나 스크린샷으로** TIL에 올리면 충분함

Python과 API 키를 대신 돌려 줄 서버가 필요할 때의 선택지:

| 방법 | 특징 |
|---|---|
| Hugging Face Spaces (Gradio) | 무료 플랜, 설정 간단 |
| Streamlit Community Cloud | 무료 플랜, Streamlit으로 UI를 짤 때 |
| FastAPI + Render/AWS | 부트캠프 후반에서 배울 방식. 공부용으로 가장 좋음 |

- 어떤 방법이든 iframe `src`만 그 주소로 교체
- 공개하면 사용량 한도(spending limit) 꼭 설정하기

---

## 7단계. TIL 작성

### 포스트에 넣으면 좋은 것
- [ ] 단계별로 **새로 알게 된 것** 한 줄씩
- [ ] 1단계(키워드) vs 2단계(LLM) 분류 결과 비교표 → LLM을 쓰는 이유를 내 말로
- [ ] 가장 오래 막혔던 에러와 해결 과정 (에러 메시지 원문 포함)
- [ ] `A | B | C` 흐름과 `assign`이 필요한 이유를 내 말로 다시 설명
- [ ] "Runnable을 왜 쓰는가?"에 대한 내 대답
- [ ] 데모 iframe (6단계를 했다면) 🐱

---

## 🆘 자주 막히는 곳

| 증상 | 의심할 곳 |
|---|---|
| `ModuleNotFoundError` | 인터프리터가 `.venv`가 맞는지 |
| `api_key` 관련 에러 | `load_dotenv()` 호출 여부, `.env` 위치 |
| `KeyError` / missing variables | 프롬프트의 `{변수}`와 `invoke`의 key 이름이 다름, 또는 `assign`을 안 써서 key가 사라짐 |
| LLM이 라벨 말고 문장으로 답함 | system 프롬프트에 "라벨 하나만" 강조, `temperature=0` |
| 결과가 문자열이 아니라 `AIMessage(...)` | `StrOutputParser` 빠짐 |
| fallback에서 타입 에러 | 2단계(dict 입력)와 1단계(문자열 입력)의 입력 모양이 다름 |
| GIPHY `401` / `403` | `GIPHY_API_KEY` 이름 철자, `.env`에 저장했는지, 키 앞뒤 공백 |
| GIPHY 응답은 200인데 GIF가 없음 | `data`가 빈 리스트인지 확인 → 검색어를 더 쉽게 (`"sad cat"`) |
| `KeyError: 'images'` 등 | JSON 구조를 `print`로 직접 확인. 리스트인데 dict처럼 꺼내고 있지 않은지 |
| retry/fallback이 GIPHY 실패를 못 잡음 | `raise_for_status()` 빠짐 |
| 고양이 사진이 안 뜸 | URL을 브라우저에서 직접 열어 보기, 태그 철자 확인 |
| 블로그에서 사진이 안 바뀜 | 브라우저 캐시 → `?t=Date.now()` |
| 블로그에서 iframe이 빈 화면 | 경로(`/assets/...`), 로컬 `jekyll s`에서 먼저 확인 |

---

## 📚 참고
- 오늘 노트: [`../1120_note.md`](../1120_note.md)
- 실습 노트북: [`../langchain-runnable/lecture.ipynb`](../langchain-runnable/lecture.ipynb)
- GIPHY 개발자 문서: https://developers.giphy.com
- 고양이 API (대타 / 블로그용): https://cataas.com
