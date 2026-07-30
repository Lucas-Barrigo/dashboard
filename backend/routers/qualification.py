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

    # Determine active pillars from answers
    answers = db.query(PillarAnswer).filter_by(project_id=project_id).all()
    active_pillars = set()
    for answer in answers:
        if answer.answer:  # True means "Yes, this pillar applies"
            pillar = answer.question_key.split("_")[0]  # P1_Q1 -> P1
            active_pillars.add(pillar)

    # Update project pillar flags
    for i in range(1, 6):
        pillar = f"P{i}"
        setattr(project, f"p{i}_active", pillar in active_pillars)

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
