from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel

from database import get_db
from models import Project, PillarQuestion, PillarAnswer
from schemas import PillarQuestionOut, PillarAnswersSubmitRequest, PillarAnswerOut, ProjectOut


class SignRequest(BaseModel):
    signed_by: str

router = APIRouter(tags=["qualification"])


@router.get("/projects/{project_id}/qualification/questions", response_model=list[PillarQuestionOut])
def get_questions(project_id: int, db: Session = Depends(get_db)):
    questions = db.query(PillarQuestion).order_by(PillarQuestion.sort_order).all()
    return questions


@router.get("/projects/{project_id}/qualification/answers", response_model=list[PillarAnswerOut])
def get_answers(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    answers = db.query(PillarAnswer).filter_by(project_id=project_id).all()
    return answers


@router.post("/projects/{project_id}/qualification/answers", response_model=list[PillarAnswerOut])
def submit_answers(project_id: int, req: PillarAnswersSubmitRequest, db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Upsert answers
    for answer_req in req.answers:
        existing = db.query(PillarAnswer).filter_by(
            project_id=project_id,
            question_key=answer_req.question_key
        ).first()
        if existing:
            existing.answer = answer_req.answer
        else:
            db.add(PillarAnswer(
                project_id=project_id,
                question_key=answer_req.question_key,
                answer=answer_req.answer
            ))

    db.commit()

    # Determine active pillars from answers (join with PillarQuestion to get pillar)
    from sqlalchemy import func
    answers_with_pillars = db.query(PillarAnswer, PillarQuestion.pillar).join(
        PillarQuestion, PillarAnswer.question_key == PillarQuestion.question_key
    ).filter(PillarAnswer.project_id == project_id).all()

    active_pillars = set()
    for answer, pillar in answers_with_pillars:
        if answer.answer:  # True means "Yes, this pillar applies"
            active_pillars.add(pillar)

    # Update project pillar flags IMMEDIATELY
    project.p1_active = "P1" in active_pillars
    project.p2_active = "P2" in active_pillars
    project.p3_active = "P3" in active_pillars
    project.p4_active = "P4" in active_pillars
    project.p5_active = "P5" in active_pillars

    db.commit()
    answers = db.query(PillarAnswer).filter_by(project_id=project_id).all()
    return answers


@router.post("/projects/{project_id}/qualification/sign", response_model=ProjectOut)
def sign_qualification(project_id: int, req: SignRequest, db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project.qualification_signed_by = req.signed_by
    project.qualification_signed_at = datetime.utcnow()
    db.commit()
    db.refresh(project)
    return project
