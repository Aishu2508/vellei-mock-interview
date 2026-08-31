from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.interview import InterviewSession, Question
from app.schemas.interview import *
from app.services.interview_engine import make_question, evaluate
from app.services.report_engine import build_report

router = APIRouter(prefix="/api/v1/mock-interviews", tags=["Mock Interviews"])

def get_session(db, iid):
    s = db.get(InterviewSession, iid)
    if not s: raise HTTPException(404, "Interview session not found")
    return s

def action_from(q, action):
    return ActionResponse(action=action, question_id=q.id, question=q.text, competency=q.competency,
                          question_type=q.question_type, difficulty=q.difficulty)

@router.post("")
def create(req: CreateInterviewRequest, db: Session=Depends(get_db)):
    s=InterviewSession(candidate_id=req.candidate_id,job_id=req.job_id,mode=req.mode,
        interview_type=req.interview_type,question_count=req.question_count,difficulty=req.difficulty,
        candidate_context=req.candidate_context,job_context=req.job_context,
        state={"covered_competencies":[],"weak_areas":[],"asked_questions":[],"followup_count":0})
    db.add(s); db.commit(); db.refresh(s); s.status="CONTEXT_READY"; db.commit()
    return {"interview_id":s.id,"status":s.status,"state":s.state}

@router.get("/{iid}")
def get(iid:str, db:Session=Depends(get_db)):
    s=get_session(db,iid); return {"interview_id":s.id,"status":s.status,"state":s.state}

@router.post("/{iid}/start", response_model=ActionResponse)
def start(iid:str, db:Session=Depends(get_db)):
    s=get_session(db,iid)
    result=make_question(s.job_context,s.candidate_context,s.state)
    q=Question(session_id=s.id,competency=result.get("competency","General"),
      question_type=result.get("question_type","technical"),difficulty=int(result.get("difficulty",3)),
      text=result.get("question",""),sequence=len(s.questions)+1)
    db.add(q); db.flush()
    st=dict(s.state); st["current_question_id"]=q.id; st["asked_questions"]=st["asked_questions"]+[q.text]
    s.state=st; s.status="QUESTIONING"; db.commit()
    return action_from(q,"ask_question")

@router.post("/{iid}/answers", response_model=ActionResponse)
def answer(iid:str, req:AnswerRequest, db:Session=Depends(get_db)):
    s=get_session(db,iid); q=db.get(Question,req.question_id)
    if not q or q.session_id!=s.id: raise HTTPException(404,"Question not found")
    q.answer_text=req.answer; q.evaluation=evaluate(q.text,q.competency,req.answer)
    st=dict(s.state)
    if q.evaluation.get("gaps"): st["weak_areas"]=list(dict.fromkeys(st["weak_areas"]+q.evaluation["gaps"]))
    answered=sum(1 for x in s.questions if x.answer_text is not None)
    if answered>=s.question_count:
        s.status="COMPLETED"; s.state=st; db.commit()
        return ActionResponse(action="complete",message="Interview completed.")
    st["latest_answer"]=req.answer; st["latest_evaluation"]=q.evaluation
    result=make_question(s.job_context,s.candidate_context,st)
    is_follow=result.get("action")=="follow_up"
    if is_follow: st["followup_count"]+=1
    q2=Question(session_id=s.id,competency=result.get("competency","General"),
      question_type=result.get("question_type","technical"),difficulty=int(result.get("difficulty",3)),
      text=result.get("question",""),sequence=len(s.questions)+1,is_followup=is_follow)
    db.add(q2); db.flush(); st["current_question_id"]=q2.id; st["asked_questions"].append(q2.text)
    s.state=st; db.commit(); return action_from(q2,"follow_up" if is_follow else "ask_question")

@router.post("/{iid}/complete")
def complete(iid:str, db:Session=Depends(get_db)):
    s=get_session(db,iid); s.status="ANALYZING"; db.commit()
    s.report=build_report(s); s.status="REPORT_READY"; db.commit(); return s.report

@router.get("/{iid}/transcript")
def transcript(iid:str, db:Session=Depends(get_db)):
    s=get_session(db,iid)
    return [{"question_id":q.id,"question":q.text,"answer":q.answer_text,"competency":q.competency,"evaluation":q.evaluation} for q in s.questions]

@router.get("/{iid}/report")
def report(iid:str, db:Session=Depends(get_db)):
    s=get_session(db,iid)
    if not s.report: raise HTTPException(404,"Report not ready")
    return s.report

@router.get("/{iid}/recommendations")
def recommendations(iid:str, db:Session=Depends(get_db)):
    s=get_session(db,iid)
    if not s.report: raise HTTPException(404,"Report not ready")
    return s.report["recommendations"]

@router.post("/evaluate", response_model=EvaluationResponse)
def developer_evaluate(req:EvaluateRequest):
    r=evaluate(req.question,req.competency,req.answer); r["question_id"]=None; return r
