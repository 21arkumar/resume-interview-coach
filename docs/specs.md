# AI-Powered Resume & Interview Coach

## Goals
- Match a resume against a job description and suggest rewrites grounded in the resume.
- Run a mock interview (text first, then voice) and give structured feedback.
- Produce a portfolio project that can be demoed end to end.

## Non-goals (for now)
- No invented experience, skills or numbers in rewrites.
- No real-time voice conversation, no WebSockets.
- No Java service or separate Python microservice.
- No claim to measure "confidence". We report observable delivery signals only.

## Stack
- Web: React, Vite, TypeScript, Tailwind CSS
- API: Python, FastAPI, Pydantic
- Database: PostgreSQL. Raw files on local disk in development.
- LLM: OpenAI-compatible API behind a provider adapter. Local option: Ollama (start with `qwen3:8b`).
- Speech-to-text: `gpt-transcribe` behind `providers/stt.py`.
- Model names live in `.env`.

## Structure
```
resume-interview-coach/
├── docs/SPEC.md
├── apps/
│   ├── web/src/
│   │   ├── features/{resume-match,interview}/
│   │   └── shared/types/        # generated from the API's OpenAPI schema
│   └── api/
│       ├── app/
│       │   ├── modules/{resumes,matching,interviews,audio}/
│       │   ├── providers/       # llm.py, stt.py
│       │   └── db/              # models, migrations, repositories
│       └── tests/{fixtures,evals}/
├── docker-compose.yml
├── .env.example
└── README.md
```

## Contracts
Pydantic models are the single source of truth.

| Endpoint | Purpose |
|---|---|
| `POST /api/resumes` | Upload or paste a resume, returns `resumeId` |
| `POST /api/matches` | `resumeId` + job description, returns `MatchReport` |
| `POST /api/interviews` | Start a session from a `MatchReport` |
| `POST /api/interviews/{id}/turns` | Submit a text or audio answer, returns `TurnEvaluation` |
| `GET /api/interviews` | Session history |
| `GET /api/interviews/{id}/export` | Markdown or JSON debrief |
| `DELETE /api/resumes/{id}` | Delete a resume and its related data |

- `MatchReport`: `coverageScore`, `matchedSkills`, `missingKeywords`, `bulletRewrites` (each cites resume line IDs)
- `TurnEvaluation`: `rubricScores`, `communicationSignals`, `followUpQuestion`, `modelAnswerOutline`

## Rules
- `coverageScore` is calculated in code: matched required skills / all required skills. The LLM extracts skills; code does the maths.
- Code rejects any rewrite citing a line that does not exist. Tests also check that rewrites are truthful.
- Invalid LLM JSON is retried once, then returned as a clear error.
- Every table holding user data has `user_id` from Chunk 1.
- Content score (accuracy, depth, STAR structure) is kept separate from delivery signals (word count, response time, hedging phrases, filler words).
- Filler-word rate ships only if tests show transcription keeps fillers.
- Voice answers show an editable transcript before scoring.
- Upload size, audio duration and rate limits are enforced on the server.
- Resume text and personal details are never logged.

## Build order
1. **Walking skeleton:** paste resume and job description, store in Postgres, show a mocked report.
2. **Real matching:** PDF text extraction, LLM adapter, strict JSON, hallucination fixtures.
3. **Text interview:** one question at a time, saved evaluations, session summary.
4. **Voice:** record, upload, transcribe, edit, score.
5. **Hardening:** login, error states, export, README diagram, recorded demo.