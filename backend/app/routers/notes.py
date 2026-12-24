from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import Note
from ..schemas import NoteCreate, NoteOut, NoteSummaryOut, NoteUpdate

public_router = APIRouter(prefix="/api/notes", tags=["notes"])
admin_router = APIRouter(prefix="/api/admin/notes", tags=["admin-notes"])


def get_note_or_404(db: Session, note_id: int) -> Note:
    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="笔记不存在")
    return note


def ordered_notes_stmt():
    # 置顶权重优先，其次按更新时间倒序
    return select(Note).order_by(Note.sort_order.desc(), Note.updated_at.desc(), Note.id.desc())


@public_router.get("", response_model=list[NoteSummaryOut])
def list_published_notes(db: Session = Depends(get_db)) -> list[Note]:
    stmt = ordered_notes_stmt().where(Note.is_published.is_(True))
    return list(db.scalars(stmt).all())


@public_router.get("/{note_id}", response_model=NoteOut)
def read_published_note(note_id: int, db: Session = Depends(get_db)) -> Note:
    note = get_note_or_404(db, note_id)
    if not note.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="笔记不存在")
    return note


@admin_router.get("", response_model=list[NoteOut])
def list_all_notes(
    db: Session = Depends(get_db), _: str = Depends(get_current_admin)
) -> list[Note]:
    return list(db.scalars(ordered_notes_stmt()).all())


@admin_router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def create_note(
    payload: NoteCreate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Note:
    data = payload.model_dump()
    for field in ("title", "category", "summary"):
        data[field] = data[field].strip()
    note = Note(**data)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@admin_router.put("/{note_id}", response_model=NoteOut)
def update_note(
    note_id: int,
    payload: NoteUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Note:
    note = get_note_or_404(db, note_id)
    data = payload.model_dump(exclude_unset=True)
    for field in ("title", "category", "summary"):
        if field in data and data[field] is not None:
            data[field] = data[field].strip()
    for field, value in data.items():
        if value is not None:
            setattr(note, field, value)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@admin_router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> None:
    note = get_note_or_404(db, note_id)
    db.delete(note)
    db.commit()
