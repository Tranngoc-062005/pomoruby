"""Thời gian biểu: thời khóa biểu trên trường, ghi chú tuần, kỳ thi, bài tập."""
from datetime import date, timedelta

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import now_vn
from ..database import get_db
from ..models import Assignment, Exam, TimetableEntry, TimetableOverride, User, WeekNote
from .. import mailer
from ..scheduler import check_reminders, left_text
from ..schemas import (
    AssignmentIn, AssignmentOut, AssignmentUpdate, ExamIn, ExamOut, NoteIn, NoteOut, TimetableIn, TimetableOut,
    WeekOverrideIn,
)
from ..security import get_current_user

router = APIRouter(prefix="/api", tags=["Thời gian biểu"])


def _own(db: Session, model, obj_id: int, user: User):
    """Lấy bản ghi theo id và chắc chắn nó thuộc người dùng hiện tại (không thì báo 404)."""
    obj = db.get(model, obj_id)
    if not obj or obj.user_id != user.id:
        raise HTTPException(404, "Không tìm thấy")
    return obj


# ----- Thời khóa biểu -----
def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def _with_week(e: TimetableEntry, ov: TimetableOverride | None) -> dict:
    data = {c.name: getattr(e, c.name) for c in TimetableEntry.__table__.columns}
    data["week_status"] = ov.status if ov else "normal"
    data["week_note"] = ov.note if ov else ""
    return data


@router.get("/timetable", response_model=list[TimetableOut])
def list_timetable(week: date | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Lịch cố định + thay đổi riêng của tuần `week` (mặc định tuần hiện tại)."""
    ws = _monday(week or now_vn().date())
    q = select(TimetableEntry).where(TimetableEntry.user_id == user.id).order_by(TimetableEntry.weekday, TimetableEntry.time_range)
    overrides = {
        o.entry_id: o
        for o in db.scalars(select(TimetableOverride).where(TimetableOverride.user_id == user.id, TimetableOverride.week_start == ws))
    }
    return [_with_week(e, overrides.get(e.id)) for e in db.scalars(q).all()]


@router.put("/timetable/{entry_id}/week/{week_start}", response_model=TimetableOut)
def set_week_override(entry_id: int, week_start: date, data: WeekOverrideIn,
                      user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Đánh dấu nghỉ / học online / ghi chú cho buổi học trong một tuần. Tuần khác không bị ảnh hưởng."""
    e = _own(db, TimetableEntry, entry_id, user)
    ws = _monday(week_start)
    ov = db.scalar(select(TimetableOverride).where(TimetableOverride.entry_id == e.id, TimetableOverride.week_start == ws))
    if data.status == "normal" and not data.note.strip():
        if ov:
            db.delete(ov)
        ov = None
    else:
        if not ov:
            ov = TimetableOverride(user_id=user.id, entry_id=e.id, week_start=ws)
            db.add(ov)
        ov.status, ov.note = data.status, data.note.strip()
    db.commit()
    return _with_week(e, ov)


@router.post("/timetable", response_model=TimetableOut)
def add_timetable(data: TimetableIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    e = TimetableEntry(user_id=user.id, **data.model_dump())
    db.add(e)
    db.commit()
    return _with_week(e, None)


@router.put("/timetable/{entry_id}", response_model=TimetableOut)
def edit_timetable(entry_id: int, data: TimetableIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    e = _own(db, TimetableEntry, entry_id, user)
    for k, v in data.model_dump().items():
        setattr(e, k, v)
    db.commit()
    return _with_week(e, None)


@router.delete("/timetable/{entry_id}", status_code=204)
def delete_timetable(entry_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    e = _own(db, TimetableEntry, entry_id, user)
    for ov in db.scalars(select(TimetableOverride).where(TimetableOverride.entry_id == e.id)):
        db.delete(ov)
    db.delete(e)
    db.commit()


# ----- Ghi chú tuần -----

@router.get("/notes/{week_start}", response_model=NoteOut)
def get_note(week_start: date, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ws = _monday(week_start)
    note = db.scalar(select(WeekNote).where(WeekNote.user_id == user.id, WeekNote.week_start == ws))
    return {"week_start": ws, "content": note.content if note else ""}


@router.put("/notes/{week_start}", response_model=NoteOut)
def save_note(week_start: date, data: NoteIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ws = _monday(week_start)
    note = db.scalar(select(WeekNote).where(WeekNote.user_id == user.id, WeekNote.week_start == ws))
    if not note:
        note = WeekNote(user_id=user.id, week_start=ws)
        db.add(note)
    note.content = data.content
    db.commit()
    return note


# ----- Kỳ thi -----
@router.get("/exams", response_model=list[ExamOut])
def list_exams(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Exam).where(Exam.user_id == user.id).order_by(Exam.exam_at)).all()


@router.post("/exams", response_model=ExamOut)
def add_exam(data: ExamIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    e = Exam(user_id=user.id, **data.model_dump())
    e.exam_at = e.exam_at.replace(tzinfo=None)
    db.add(e)
    db.commit()
    return e


@router.delete("/exams/{exam_id}", status_code=204)
def delete_exam(exam_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(_own(db, Exam, exam_id, user))
    db.commit()


# ----- Bài tập -----
def _reset_reminders(a: Assignment):
    """Đặt lại cờ nhắc theo hạn mới. Bài tạo khi chỉ còn < 24h thì bỏ qua mail '3 ngày'."""
    left = a.due_at - now_vn()
    a.reminded_1d = False
    a.reminded_3d = left <= timedelta(days=1)


@router.get("/assignments", response_model=list[AssignmentOut])
def list_assignments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = select(Assignment).where(Assignment.user_id == user.id).order_by(Assignment.done, Assignment.due_at)
    return db.scalars(q).all()


@router.post("/assignments", response_model=AssignmentOut)
def add_assignment(data: AssignmentIn, bg: BackgroundTasks, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    due = data.due_at.replace(tzinfo=None)
    if due <= now_vn():
        raise HTTPException(400, "Hạn nộp phải ở tương lai")
    a = Assignment(user_id=user.id, title=data.title.strip(), content=data.content, due_at=due)
    _reset_reminders(a)
    db.add(a)
    db.commit()
    # Gửi ngay mail xác nhận đã thêm bài tập, rồi kiểm tra nhắc hạn (bài sát hạn được nhắc luôn)
    bg.add_task(mailer.mail_assignment_created, user.email, user.full_name, a.title, a.content, a.due_at, left_text(a.due_at - now_vn()))
    bg.add_task(check_reminders)
    return a


@router.put("/assignments/{aid}", response_model=AssignmentOut)
def edit_assignment(aid: int, data: AssignmentUpdate, bg: BackgroundTasks, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = _own(db, Assignment, aid, user)
    changes = data.model_dump(exclude_unset=True)
    for k, v in changes.items():
        if k == "due_at" and v is not None:
            v = v.replace(tzinfo=None)
        setattr(a, k, v)
    if "due_at" in changes:
        if a.due_at <= now_vn():
            raise HTTPException(400, "Hạn nộp phải ở tương lai")
        _reset_reminders(a)
        a.reminded_due = False
        bg.add_task(check_reminders)
    db.commit()
    return a


@router.delete("/assignments/{aid}", status_code=204)
def delete_assignment(aid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(_own(db, Assignment, aid, user))
    db.commit()
