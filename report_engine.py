def build_report(session):
    evaluations = [q.evaluation for q in session.questions if q.evaluation]
    scores = [float(e.get("overall_score",0)) for e in evaluations]
    overall = round(sum(scores)/len(scores),2) if scores else 0
    competency_scores = {}
    for q in session.questions:
        if q.evaluation:
            competency_scores.setdefault(q.competency, []).append(float(q.evaluation.get("overall_score",0)))
    competency_scores = {k:round(sum(v)/len(v),2) for k,v in competency_scores.items()}
    strengths = list(dict.fromkeys(x for e in evaluations for x in e.get("strengths",[])))[:10]
    gaps = list(dict.fromkeys(x for e in evaluations for x in e.get("gaps",[])))[:10]
    recommendations = [{"gap":g,"action":f"Practice {g} with role-specific interview questions.","priority":"high"} for g in gaps]
    return {"interview_id":session.id,"overall_score":overall,"competency_scores":competency_scores,
            "strengths":strengths,"gaps":gaps,"recommendations":recommendations,
            "limitations":["AI assessment is advisory and not an automatic hiring decision."]}
