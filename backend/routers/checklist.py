from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_
from sqlalchemy.orm import Session

from database import get_db
from models import Project, ChecklistQuestion, ChecklistAnswer
from schemas import (
    ChecklistQuestionWithAnswerOut,
    ChecklistAnswerSubmit,
    ChecklistAnswerOut,
    ChecklistSummary,
    ChecklistSummaryByPillar,
    ChecklistSummaryByFase,
    ChecklistSignatureOut,
    ChecklistSignRequest,
)
from models import ChecklistSignature, ControlFeedback
from schemas import ControlFeedbackSubmit, ControlFeedbackOut, ControlFeedbackListOut

router = APIRouter(tags=["checklist"])


@router.get("/projects/{project_id}/checklist", response_model=list[ChecklistQuestionWithAnswerOut])
def get_checklist(
    project_id: int,
    fase: str = Query(None),
    pillar: str = Query(None),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    query = db.query(ChecklistQuestion)
    if fase:
        query = query.filter_by(fase=fase)
    if pillar:
        query = query.filter_by(pillar=pillar)

    questions = query.order_by(ChecklistQuestion.sort_order).all()

    # Enrich with answers and pillar_active flags
    result = []
    for q in questions:
        answer = db.query(ChecklistAnswer).filter_by(
            project_id=project_id,
            question_id=q.id
        ).first()

        pillar_num = int(q.pillar[1])
        pillar_active = getattr(project, f"p{pillar_num}_active", False)

        result.append(ChecklistQuestionWithAnswerOut(
            id=q.id,
            fase=q.fase,
            pillar=q.pillar,
            dora_article=q.dora_article,
            topic_title=q.topic_title,
            control_description=q.control_description,
            question_text=q.question_text,
            sort_order=q.sort_order,
            pillar_active=pillar_active,
            answer=answer.answer if answer else None,
        ))

    return result


@router.post("/projects/{project_id}/checklist/answers", response_model=ChecklistAnswerOut)
def submit_answer(
    project_id: int,
    req: ChecklistAnswerSubmit,
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    question = db.query(ChecklistQuestion).filter_by(id=req.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Upsert answer
    existing = db.query(ChecklistAnswer).filter_by(
        project_id=project_id,
        question_id=req.question_id
    ).first()

    if existing:
        existing.answer = req.answer
        existing.comment = req.comment
        existing.answered_by = req.answered_by
    else:
        existing = ChecklistAnswer(
            project_id=project_id,
            question_id=req.question_id,
            answer=req.answer,
            comment=req.comment,
            answered_by=req.answered_by
        )
        db.add(existing)

    db.commit()
    db.refresh(existing)
    return existing


@router.get("/projects/{project_id}/checklist/summary", response_model=ChecklistSummary)
def get_summary(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get all questions for this project (only active pillars)
    active_pillars = project.get_active_pillars()
    all_questions = db.query(ChecklistQuestion).all()
    relevant_questions = [q for q in all_questions if q.pillar in active_pillars]

    # Get all answers for this project
    answers = db.query(ChecklistAnswer).filter_by(project_id=project_id).all()
    answer_map = {a.question_id: a.answer for a in answers}

    # Calculate overall stats
    total = len(relevant_questions)
    answered = sum(1 for q in relevant_questions if q.id in answer_map and answer_map[q.id])
    sim = sum(1 for q in relevant_questions if answer_map.get(q.id) == "sim")
    nao = sum(1 for q in relevant_questions if answer_map.get(q.id) == "nao")
    nao_aplicavel = sum(1 for q in relevant_questions if answer_map.get(q.id) == "nao_aplicavel")
    em_curso = sum(1 for q in relevant_questions if answer_map.get(q.id) == "em_curso")

    # By pillar
    by_pillar = []
    for pillar in ["P1", "P2", "P3", "P4", "P5"]:
        pillar_questions = [q for q in relevant_questions if q.pillar == pillar]
        pillar_answered = sum(1 for q in pillar_questions if q.id in answer_map and answer_map[q.id])
        pillar_sim = sum(1 for q in pillar_questions if answer_map.get(q.id) == "sim")
        pillar_nao = sum(1 for q in pillar_questions if answer_map.get(q.id) == "nao")
        pillar_nao_aplicavel = sum(1 for q in pillar_questions if answer_map.get(q.id) == "nao_aplicavel")
        pillar_em_curso = sum(1 for q in pillar_questions if answer_map.get(q.id) == "em_curso")

        if pillar_questions:  # only include if there are questions
            by_pillar.append(ChecklistSummaryByPillar(
                pillar=pillar,
                total=len(pillar_questions),
                answered=pillar_answered,
                sim=pillar_sim,
                nao=pillar_nao,
                nao_aplicavel=pillar_nao_aplicavel,
                em_curso=pillar_em_curso
            ))

    # By fase
    by_fase = []
    fases = ["Requisitos e Planeamento", "Design e Arquitetura", "Implementação", "Testes", "Deployment e Operações"]
    for fase in fases:
        fase_questions = [q for q in relevant_questions if q.fase == fase]
        fase_answered = sum(1 for q in fase_questions if q.id in answer_map and answer_map[q.id])
        fase_sim = sum(1 for q in fase_questions if answer_map.get(q.id) == "sim")
        fase_nao = sum(1 for q in fase_questions if answer_map.get(q.id) == "nao")
        fase_nao_aplicavel = sum(1 for q in fase_questions if answer_map.get(q.id) == "nao_aplicavel")
        fase_em_curso = sum(1 for q in fase_questions if answer_map.get(q.id) == "em_curso")

        if fase_questions:
            by_fase.append(ChecklistSummaryByFase(
                fase=fase,
                total=len(fase_questions),
                answered=fase_answered,
                sim=fase_sim,
                nao=fase_nao,
                nao_aplicavel=fase_nao_aplicavel,
                em_curso=fase_em_curso
            ))

    return ChecklistSummary(
        total=total,
        answered=answered,
        sim=sim,
        nao=nao,
        nao_aplicavel=nao_aplicavel,
        em_curso=em_curso,
        by_pillar=by_pillar,
        by_fase=by_fase
    )



@router.get("/projects/{project_id}/checklist/signatures", response_model=list[ChecklistSignatureOut])
def get_signatures(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    sigs = db.query(ChecklistSignature).filter_by(project_id=project_id).all()
    return sigs


@router.post("/projects/{project_id}/checklist/sign", response_model=ChecklistSignatureOut)
def sign_fase(project_id: int, req: ChecklistSignRequest, db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # upsert signature for project+fase
    existing = db.query(ChecklistSignature).filter_by(project_id=project_id, fase=req.fase).first()
    from datetime import datetime

    if existing:
        existing.signed_by = req.signed_by
        existing.signed_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing

    sig = ChecklistSignature(
        project_id=project_id,
        fase=req.fase,
        signed_by=req.signed_by,
        signed_at=datetime.utcnow()
    )
    db.add(sig)
    db.commit()
    db.refresh(sig)
    return sig


@router.post("/projects/{project_id}/checklist/feedback", response_model=ControlFeedbackOut)
def submit_feedback(project_id: int, req: ControlFeedbackSubmit, db: Session = Depends(get_db)):
    if not db.query(Project).filter_by(id=project_id).first():
        raise HTTPException(status_code=404, detail="Project not found")
    if not db.query(ChecklistQuestion).filter_by(id=req.question_id).first():
        raise HTTPException(status_code=404, detail="Control not found")
    fb = ControlFeedback(project_id=project_id, **req.model_dump())
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return fb


@router.get("/feedback", response_model=list[ControlFeedbackListOut])
def list_feedback(db: Session = Depends(get_db)):
    rows = (
        db.query(ControlFeedback, Project.name, ChecklistQuestion)
        .join(Project, Project.id == ControlFeedback.project_id)
        .join(ChecklistQuestion, ChecklistQuestion.id == ControlFeedback.question_id)
        .order_by(ControlFeedback.created_at.desc())
        .all()
    )
    return [
        ControlFeedbackListOut(
            **ControlFeedbackOut.model_validate(fb).model_dump(),
            project_name=name,
            fase=q.fase,
            control_description=q.control_description,
        )
        for fb, name, q in rows
    ]
