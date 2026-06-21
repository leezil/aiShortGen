# AI-ShortGen (10시간 MVP)

주제 입력 → Gemini 대본 → 자막 수정 → MoviePy 영상 합성 (로컬)

## 사전 요구사항

- Node.js 20+
- Python 3.11+
- FFmpeg (`ffmpeg -version`)
- Docker Desktop (API 실행용, 선택)
- [Gemini API 키](https://aistudio.google.com/apikey)

## 설정

```powershell
cd aiMovieEditor
copy .env.example .env
# .env 에 GEMINI_API_KEY 입력
```

## 실행

### 1) API (Docker)

```powershell
docker compose up --build
```

### 2) 프론트엔드

```powershell
cd apps/web
npm run dev
```

브라우저: http://localhost:3000/create

## API 없이 로컬 Python

```powershell
cd apps/api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATA_DIR="../../data"
$env:GEMINI_API_KEY="your-key"
uvicorn app.main:app --reload --port 8000
```

## 문서

- **[심화 프로젝트 발표자료 PDF](docs/AI-ShortGen-심화프로젝트-발표자료.pdf)** · [HTML](docs/AI-ShortGen-심화프로젝트-발표자료.html)
- **[학습 성찰 보고서 PDF](docs/AI-ShortGen-학습성찰-보고서.pdf)** · [HTML](docs/AI-ShortGen-학습성찰-보고서.html) · [Markdown](docs/AI-ShortGen-학습성찰-보고서.md)
- **[작업 이어하기 가이드](docs/작업-이어하기.md)** — 세션 재개·트러블슈팅·백로그
- [풀 설계서](docs/AI-ShortGen-설계서.html)
- [10시간 MVP 계획](docs/AI-ShortGen-10시간-MVP-계획.html)
