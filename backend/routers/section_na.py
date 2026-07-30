from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import SectionExclusion
from schemas import SectionExclusionCreate, SectionExclusionRead
from routers._helpers import get_template_or_404, after_save

router = APIRouter(prefix="/projects/{project_id}/templates", tags=["section-na"])


@router.get("/{template_type}/{sprint}/section-na", response_model=List[SectionExclusionRead])
def list_exclusions(project_id: int, template_type: str, sprint: int, db: Session = Depends(get_db)):
    t = get_template_or_404(project_id, template_type, sprint, db)
    return db.query(SectionExclusion).filter_by(template_id=t.id).all()


@router.post("/{template_type}/{sprint}/section-na", response_model=SectionExclusionRead, status_code=201)
def add_exclusion(project_id: int, template_type: str, sprint: int,
                  body: SectionExclusionCreate, db: Session = Depends(get_db)):
    t = get_template_or_404(project_id, template_type, sprint, db)
    if db.query(SectionExclusion).filter_by(template_id=t.id, section_key=body.section_key).first():
        raise HTTPException(409, f"Secção '{body.section_key}' já está marcada como N/A")
    excl = SectionExclusion(template_id=t.id, section_key=body.section_key, justification=body.justification)
    db.add(excl)
    db.flush()
    after_save(db, t, t.project)
    db.refresh(excl)
    return excl


@router.delete("/{template_type}/{sprint}/section-na/{section_key}", status_code=204)
def remove_exclusion(project_id: int, template_type: str, sprint: int,
                     section_key: str, db: Session = Depends(get_db)):
    t = get_template_or_404(project_id, template_type, sprint, db)
    excl = db.query(SectionExclusion).filter_by(template_id=t.id, section_key=section_key).first()
    if not excl:
        raise HTTPException(404, "Exclusão não encontrada")
    db.delete(excl)
    db.flush()
    after_save(db, t, t.project)
