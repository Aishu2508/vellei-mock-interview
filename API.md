# Vellei AI Mock Interview Platform — API Reference

**Version:** 1.0.0
**API Specification:** OAS 3.1
**Base URL:** `http://127.0.0.1:8000`

Interactive Swagger docs are available at [`/docs`](http://127.0.0.1:8000/docs), and the raw OpenAPI schema at [`/openapi.json`](http://127.0.0.1:8000/openapi.json) whenever the server is running.

---

## Table of Contents

- [System APIs](#system-apis)
  - [Root](#root)
  - [Health Check](#health-check)
- [Mock Interview APIs](#mock-interview-apis)
  - [Create Mock Interview](#1-create-mock-interview)
  - [Get Interview](#2-get-interview)
  - [Start Interview](#3-start-interview)
  - [Submit Answer](#4-submit-answer)
  - [Complete Interview](#5-complete-interview)
  - [Get Interview Transcript](#6-get-interview-transcript)
  - [Get Interview Report](#7-get-interview-report)
  - [Get Recommendations](#8-get-recommendations)
- [Interview Flow](#interview-flow)
- [API Summary](#api-summary)
- [Notes](#notes)

---

## System APIs

### Root

`GET /`

Checks whether the application is running.

**Request**
```bash
curl -X GET 'http://127.0.0.1:8000/' -H 'accept: application/json'
```

**Response — 200 OK**
```json
{
  "message": "Vellei AI Mock Interview Platform",
  "status": "running",
  "docs": "/docs"
}
```

### Health Check

`GET /health`

Checks the health status of the application.

**Request**
```bash
curl -X GET 'http://127.0.0.1:8000/health' -H 'accept: application/json'
```

**Response — 200 OK**
```json
{
  "status": "healthy",
  "service": "Vellei AI Mock Interview Platform"
}
```

---

## Mock Interview APIs

All mock interview endpoints are prefixed with `/api/v1/mock-interviews`.

### 1. Create Mock Interview

`POST /api/v1/mock-interviews`

Creates a new mock interview session using candidate and job context.

**Request Body**

| Field | Type | Required | Description |
|---|---|---|---|
| `candidate_id` | string | ✅ | Unique identifier for the candidate |
| `job_id` | string | ✅ | Unique identifier for the job |
| `mode` | string | ✅ | Interview mode. Currently only `"text"` is supported |
| `interview_type` | string | ✅ | One of `technical`, `behavioral`, `mixed`, `situational`, `project` |
| `question_count` | integer | ✅ | Number of questions to ask (1–50) |
| `difficulty` | string | ✅ | One of `easy`, `medium`, `hard`, `adaptive` |
| `candidate_context` | object | ✅ | Candidate skills, experience, etc. |
| `job_context` | object | ✅ | Job role and required skills |

```json
{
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
}
```

**Response — 200 OK**
```json
{
  "interview_id": "b063000b-d7ac-4d31-9d28-1eb3191f1d2b",
  "status": "CONTEXT_READY",
  "state": {
    "covered_competencies": [],
    "weak_areas": [],
    "asked_questions": [],
    "followup_count": 0,
    "answered_count": 0,
    "question_count": 3
  }
}
```

---

### 2. Get Interview

`GET /api/v1/mock-interviews/{iid}`

Retrieves the current interview details, including its state and question count.

**Request**
```bash
curl -X GET 'http://127.0.0.1:8000/api/v1/mock-interviews/b063000b-d7ac-4d31-9d28-1eb3191f1d2b' \
  -H 'accept: application/json'
```

**Response — 200 OK**
```json
{
  "interview_id": "b063000b-d7ac-4d31-9d28-1eb3191f1d2b",
  "candidate_id": "6ea79b78-794a-4930-911d-5da3e02f5167",
  "job_id": "your-job-id",
  "status": "CONTEXT_READY",
  "question_count": 3,
  "questions_asked": 0,
  "state": {
    "covered_competencies": [],
    "weak_areas": [],
    "asked_questions": [],
    "followup_count": 0,
    "answered_count": 0,
    "question_count": 3
  },
  "questions": []
}
```

**Errors**
- `404 Not Found` — if `iid` does not correspond to an existing interview session.

---

### 3. Start Interview

`POST /api/v1/mock-interviews/{iid}/start`

Starts the interview and generates the first question.

**Request**
```bash
curl -X POST 'http://127.0.0.1:8000/api/v1/mock-interviews/b063000b-d7ac-4d31-9d28-1eb3191f1d2b/start' \
  -H 'accept: application/json' -d ''
```

**Response — 200 OK**
```json
{
  "action": "ask_question",
  "question_id": "4086df79-a516-45be-9389-8656f2d872ac",
  "question": "Explain your experience with Java and Spring Boot.",
  "competency": "Java Backend",
  "question_type": "technical",
  "difficulty": 3,
  "message": "Interview started. Please answer the question."
}
```

---

### 4. Submit Answer

`POST /api/v1/mock-interviews/{iid}/answers`

Submits the candidate's answer to the current interview question and returns the next question (or a completion signal, if this was the last one).

**Request Body**

| Field | Type | Required | Description |
|---|---|---|---|
| `question_id` | string | ✅ | ID of the question being answered |
| `answer` | string | ✅ | Candidate's answer (1–12,000 chars) |
| `client_timestamp` | string (ISO 8601) | ❌ | Timestamp of when the answer was submitted |

```json
{
  "question_id": "4086df79-a516-45be-9389-8656f2d872ac",
  "answer": "I have experience developing backend applications using Java and Spring Boot. I have worked with REST APIs, Spring Data JPA, Hibernate, and PostgreSQL. I have implemented CRUD operations, dependency injection, exception handling, and API validation. I have also tested APIs using Postman and written unit tests using JUnit and Mockito.",
  "client_timestamp": "2026-08-31T12:16:31.133Z"
}
```

**Response — subsequent question**
```json
{
  "action": "ask_question",
  "question_id": "6bb5e08c-f78c-4ea3-bc5f-3a830d2a53be",
  "question": "What is dependency injection in Spring Boot and why is it useful?",
  "competency": "Spring Boot",
  "question_type": "technical",
  "difficulty": 3,
  "message": "Next interview question generated."
}
```

> The same endpoint is reused for every subsequent answer submission.

**Response — final answer**

When the last configured question has been answered, the `action` field switches to `"complete"`:

```json
{
  "action": "complete",
  "question_id": "f0af7b25-bb02-4101-9694-9883cf6b785e",
  "question": "How would you design a REST API using Spring Boot?",
  "competency": "REST API",
  "question_type": "technical",
  "difficulty": 4,
  "message": "Interview completed successfully."
}
```

**Errors**
- `404 Not Found` — if `iid` or `question_id` do not exist, or the question doesn't belong to this session.

---

### 5. Complete Interview

`POST /api/v1/mock-interviews/{iid}/complete`

Completes the interview and generates the final performance report.

**Request**
```bash
curl -X POST 'http://127.0.0.1:8000/api/v1/mock-interviews/b063000b-d7ac-4d31-9d28-1eb3191f1d2b/complete' \
  -H 'accept: application/json' -d ''
```

**Response — 200 OK**
```json
{
  "interview_id": "b063000b-d7ac-4d31-9d28-1eb3191f1d2b",
  "status": "REPORT_READY",
  "overall_score": 8,
  "performance_level": "Very Good",
  "total_questions": 3,
  "answered_questions": 3,
  "competency_scores": {
    "Java Backend": 8,
    "Spring Boot": 7,
    "REST API": 9
  },
  "strengths": [
    "Provided a reasonably detailed answer.",
    "Included relevant technical concepts."
  ],
  "gaps": [
    "Provide examples from projects or practical experience."
  ],
  "recommendations": [
    {
      "gap": "Provide examples from projects or practical experience.",
      "action": "Practice provide examples from projects or practical experience. using role-specific interview questions and practical examples.",
      "priority": "high"
    }
  ],
  "limitations": [
    "This assessment is advisory.",
    "It is not an automatic hiring decision."
  ]
}
```

---

### 6. Get Interview Transcript

`GET /api/v1/mock-interviews/{iid}/transcript`

Returns all questions, candidate answers, and their evaluations for the interview.

**Request**
```bash
curl -X GET 'http://127.0.0.1:8000/api/v1/mock-interviews/b063000b-d7ac-4d31-9d28-1eb3191f1d2b/transcript' \
  -H 'accept: application/json'
```

**Response fields**

| Field | Description |
|---|---|
| `interview_id` | Interview session ID |
| `status` | Current interview status |
| `total_questions` | Total number of configured questions |
| `transcript[].question_id` | Question ID |
| `transcript[].sequence` | Order in which the question was asked |
| `transcript[].question` | Question text |
| `transcript[].answer` | Candidate's answer |
| `transcript[].competency` | Competency being assessed |
| `transcript[].question_type` | Question type (e.g. `technical`) |
| `transcript[].difficulty` | Difficulty level (1–5) |
| `transcript[].is_followup` | Whether this was a follow-up question |
| `transcript[].evaluation.score` | Evaluation score |
| `transcript[].evaluation.strengths` | Identified strengths |
| `transcript[].evaluation.gaps` | Identified gaps |
| `transcript[].evaluation.feedback` | Free-text feedback |
| `transcript[].evaluation.needs_followup` | Whether a follow-up was warranted |
| `transcript[].evaluation.confidence` | Model confidence in the evaluation (0–1) |

**Response — 200 OK**
```json
{
  "interview_id": "b063000b-d7ac-4d31-9d28-1eb3191f1d2b",
  "status": "REPORT_READY",
  "total_questions": 3,
  "transcript": [
    {
      "question_id": "4086df79-a516-45be-9389-8656f2d872ac",
      "sequence": 1,
      "question": "Explain your experience with Java and Spring Boot.",
      "answer": "I have experience developing backend applications using Java and Spring Boot.",
      "competency": "Java Backend",
      "question_type": "technical",
      "difficulty": 3,
      "is_followup": false,
      "evaluation": {
        "score": 8,
        "strengths": [
          "Provided a reasonably detailed answer.",
          "Included relevant technical concepts."
        ],
        "gaps": [
          "Provide examples from projects or practical experience."
        ],
        "feedback": "Good answer. The main concepts are covered, but adding more technical detail and practical examples would make it stronger.",
        "needs_followup": false,
        "overall_score": 8,
        "confidence": 0.8
      }
    }
  ]
}
```

---

### 7. Get Interview Report

`GET /api/v1/mock-interviews/{iid}/report`

Returns the final performance report after the interview has been completed.

**Request**
```bash
curl -X GET 'http://127.0.0.1:8000/api/v1/mock-interviews/b063000b-d7ac-4d31-9d28-1eb3191f1d2b/report' \
  -H 'accept: application/json'
```

**Response — 200 OK**
```json
{
  "interview_id": "b063000b-d7ac-4d31-9d28-1eb3191f1d2b",
  "status": "REPORT_READY",
  "overall_score": 8,
  "performance_level": "Very Good",
  "total_questions": 3,
  "answered_questions": 3,
  "competency_scores": {
    "Java Backend": 8,
    "Spring Boot": 7,
    "REST API": 9
  },
  "strengths": [
    "Provided a reasonably detailed answer.",
    "Included relevant technical concepts."
  ],
  "gaps": [
    "Provide examples from projects or practical experience."
  ],
  "recommendations": [
    {
      "gap": "Provide examples from projects or practical experience.",
      "action": "Practice provide examples from projects or practical experience. using role-specific interview questions and practical examples.",
      "priority": "high"
    }
  ],
  "limitations": [
    "This assessment is advisory.",
    "It is not an automatic hiring decision."
  ]
}
```

**Errors**
- `404 Not Found` — if the report has not been generated yet (interview not completed).

---

### 8. Get Recommendations

`GET /api/v1/mock-interviews/{iid}/recommendations`

Returns personalized recommendations based on the candidate's interview performance.

**Request**
```bash
curl -X GET 'http://127.0.0.1:8000/api/v1/mock-interviews/b063000b-d7ac-4d31-9d28-1eb3191f1d2b/recommendations' \
  -H 'accept: application/json'
```

**Response — 200 OK**
```json
{
  "interview_id": "b063000b-d7ac-4d31-9d28-1eb3191f1d2b",
  "recommendations": [
    {
      "gap": "Provide examples from projects or practical experience.",
      "action": "Practice provide examples from projects or practical experience. using role-specific interview questions and practical examples.",
      "priority": "high"
    }
  ]
}
```

**Errors**
- `404 Not Found` — if the report has not been generated yet (interview not completed).

---

## Interview Flow

```
Create Mock Interview
        ↓
   Get Interview
        ↓
  Start Interview
        ↓
     Question 1
        ↓
   Submit Answer
        ↓
     Question 2
        ↓
   Submit Answer
        ↓
     Question 3
        ↓
   Submit Answer
        ↓
 Complete Interview
        ↓
  Generate Report
        ↓
   View Transcript
        ↓
 View Recommendations
```

---

## API Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | Check application status |
| GET | `/health` | Check application health |
| POST | `/api/v1/mock-interviews` | Create mock interview |
| GET | `/api/v1/mock-interviews/{iid}` | Get interview details |
| POST | `/api/v1/mock-interviews/{iid}/start` | Start interview |
| POST | `/api/v1/mock-interviews/{iid}/answers` | Submit answer and receive next question |
| POST | `/api/v1/mock-interviews/{iid}/complete` | Complete interview and generate report |
| GET | `/api/v1/mock-interviews/{iid}/transcript` | Get interview transcript |
| GET | `/api/v1/mock-interviews/{iid}/report` | Get final report |
| GET | `/api/v1/mock-interviews/{iid}/recommendations` | Get recommendations |

---

## Notes

- Interactive documentation (Swagger UI) is available at [`/docs`](http://127.0.0.1:8000/docs) whenever the server is running.
- The raw OpenAPI specification is available at [`/openapi.json`](http://127.0.0.1:8000/openapi.json).
- A standalone `POST /api/v1/mock-interviews/evaluate` endpoint exists in the codebase (for developer/debug evaluation of a single Q&A pair) but is **intentionally excluded** from this reference, since the interview flow already performs answer evaluation as part of `POST /api/v1/mock-interviews/{iid}/answers`.
- All assessments produced by this platform are **advisory** and are not intended to be used as an automatic hiring decision.
