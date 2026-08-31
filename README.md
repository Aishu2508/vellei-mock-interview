# vellei-mock-interview
# Vellei AI Mock Interview Platform

Vellei is a local, AI-powered mock interview platform built with **FastAPI**. It conducts adaptive technical interviews, evaluates candidate answers in real time, generates follow-up questions, and produces a final performance report with actionable recommendations.

> ⚠️ **Status:** MVP. Assessments produced by this platform are advisory only and are not intended for automated hiring decisions.

---

## ✨ Features

- 🧠 **Adaptive questioning** — questions and follow-ups are generated based on the candidate's skills, the job requirements, and prior answers.
- 📝 **Answer evaluation** — every submitted answer is scored and evaluated for strengths and gaps.
- 📊 **Final performance report** — overall score, per-competency scores, strengths, gaps, and prioritized recommendations.
- 📜 **Full transcript** — every question, answer, and evaluation is recorded and retrievable.
- 💾 **Local persistence** — interview sessions are stored in a local SQLite database (configurable via `DATABASE_URL`).
- 📚 **Interactive API docs** — Swagger UI available out of the box at `/docs`.

---

## 🏗️ Tech Stack

| Component        | Technology                |
|-------------------|----------------------------|
| Web framework     | FastAPI                   |
| Server            | Uvicorn                   |
| ORM               | SQLAlchemy                |
| Data validation   | Pydantic / Pydantic Settings |
| Database (default)| SQLite                    |
| AI provider       | OpenAI API                |
| Testing           | Pytest, HTTPX             |

---

## 📁 Project Structure

```
vellei_mock_interview/
├── app/
│   ├── main.py                  # FastAPI app entrypoint
│   ├── config.py                # Environment-based settings
│   ├── database.py              # SQLAlchemy engine/session setup
│   ├── models/
│   │   └── interview.py         # InterviewSession & Question ORM models
│   ├── routers/
│   │   └── mock_interview.py    # All /api/v1/mock-interviews endpoints
│   ├── schemas/
│   │   └── interview.py         # Pydantic request/response schemas
│   └── services/
│       ├── interview_engine.py  # Question generation & answer evaluation logic
│       ├── report_engine.py     # Final report generation
│       └── llm_service.py       # OpenAI client wrapper
├── tests/
│   ├── test_api.py
│   └── test_weights.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.12+
- An [OpenAI API key](https://platform.openai.com/api-keys)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/vellei_mock_interview.git
cd vellei_mock_interview
```

### 2. Create a virtual environment

**Windows (PowerShell):**
```powershell
py -3.12 -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3.12 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env   # Windows: copy .env.example .env
```

Edit `.env` and set your OpenAI key:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./mock_interview.db
```

### 5. Run the server

```bash
uvicorn app.main:app --reload
```

The API will be available at **http://127.0.0.1:8000**, with interactive Swagger docs at **http://127.0.0.1:8000/docs** and the raw OpenAPI schema at **http://127.0.0.1:8000/openapi.json**.

---

## 🔌 API Overview

Full endpoint reference: [`docs/API.md`](docs/API.md)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | Check application status |
| GET | `/health` | Check application health |
| POST | `/api/v1/mock-interviews` | Create a mock interview |
| GET | `/api/v1/mock-interviews/{iid}` | Get interview details |
| POST | `/api/v1/mock-interviews/{iid}/start` | Start interview & get first question |
| POST | `/api/v1/mock-interviews/{iid}/answers` | Submit an answer & get the next question |
| POST | `/api/v1/mock-interviews/{iid}/complete` | Complete interview & generate report |
| GET | `/api/v1/mock-interviews/{iid}/transcript` | Get full interview transcript |
| GET | `/api/v1/mock-interviews/{iid}/report` | Get final performance report |
| GET | `/api/v1/mock-interviews/{iid}/recommendations` | Get personalized recommendations |

### Typical interview flow

```
Create Mock Interview
        │
        ▼
   Get Interview
        │
        ▼
  Start Interview ───► Question 1
        │
        ▼
   Submit Answer ───► Question 2
        │
        ▼
   Submit Answer ───► Question 3
        │
        ▼
   Submit Answer ───► Complete
        │
        ▼
 Complete Interview ───► Report Generated
        │
        ├──► View Transcript
        └──► View Recommendations
```

### Quick example

```bash
# 1. Create a mock interview
curl -X POST http://127.0.0.1:8000/api/v1/mock-interviews \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": "6ea79b78-794a-4930-911d-5da3e02f5167",
    "job_id": "your-job-id",
    "mode": "text",
    "interview_type": "technical",
    "question_count": 3,
    "difficulty": "adaptive",
    "candidate_context": {
      "skills": ["Java", "Spring Boot", "REST API", "JPA", "Hibernate", "PostgreSQL"],
      "experience": "Backend development"
    },
    "job_context": {
      "role": "Java Backend Developer",
      "required_skills": ["Java", "Spring Boot", "REST API", "SQL", "JPA", "Hibernate"]
    }
  }'

# 2. Start the interview
curl -X POST http://127.0.0.1:8000/api/v1/mock-interviews/{interview_id}/start

# 3. Submit an answer
curl -X POST http://127.0.0.1:8000/api/v1/mock-interviews/{interview_id}/answers \
  -H "Content-Type: application/json" \
  -d '{
    "question_id": "{question_id}",
    "answer": "I have experience developing backend applications using Java and Spring Boot..."
  }'

# 4. Complete the interview and get the report
curl -X POST http://127.0.0.1:8000/api/v1/mock-interviews/{interview_id}/complete
```

See [`docs/API.md`](docs/API.md) for the complete request/response reference, including the transcript, report, and recommendations endpoints.

---

## 🧪 Running Tests

```bash
pytest
```

---

## ✅ Verified Test Run

The full interview flow was tested end-to-end with 3 technical questions for a Java Backend Developer role:

| # | Competency | Difficulty | Score |
|---|------------|------------|-------|
| 1 | Java Backend | 3 | 8/10 |
| 2 | Spring Boot | 3 | 7/10 |
| 3 | REST API | 4 | 9/10 |

**Final Result:** Overall Score `8/10` · Performance Level `Very Good` · Status `REPORT_READY`

---

## ⚠️ Limitations

- This is an MVP; question generation and evaluation quality depend on the configured LLM.
- Assessments are **advisory** and should not be used as the sole basis for hiring decisions.
- Currently supports **text-mode** interviews only.

---

## 📄 License

Add your preferred license here (e.g. MIT).

## 🤝 Contributing

Contributions, issues, and feature requests are welcome. Feel free to open an issue or submit a pull request.
