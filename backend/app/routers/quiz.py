"""Trắc nghiệm đánh giá mức tập trung → gợi ý thời lượng phiên."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import QuizResult, User
from ..schemas import ApplyIn, QuizIn, UserOut
from ..security import get_current_user
from ..services.scoring import OPTIONS, QUESTIONS, compute_score, suggestion

router = APIRouter(prefix="/api/quiz", tags=["Trắc nghiệm"])


@router.get("/questions")
def questions(user: User = Depends(get_current_user)):
    return {"options": OPTIONS, "questions": [q for q, _ in QUESTIONS]}


@router.post("/submit")
def submit(data: QuizIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        level = compute_score(data.answers)
    except ValueError as e:
        raise HTTPException(400, str(e))
    db.add(QuizResult(user_id=user.id, answers=data.answers, score=level))
    user.focus_level = level
    db.commit()
    return suggestion(level)


@router.post("/apply", response_model=UserOut)
def apply(data: ApplyIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.focus_min = data.focus_min
    user.short_break_min = data.short_break_min
    user.long_break_min = data.long_break_min
    db.commit()
    return user
