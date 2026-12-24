from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import ResumeItem
from ..schemas import (
    ResumeItemCreate,
    ResumeItemOut,
    ResumeItemUpdate,
    ResumeOut,
)

public_router = APIRouter(prefix="/api/resume", tags=["resume"])
admin_router = APIRouter(prefix="/api/admin/resume-items", tags=["admin-resume"])

KINDS = ("experience", "education", "project", "skill")


def get_item_or_404(db: Session, item_id: int) -> ResumeItem:
    item = db.get(ResumeItem, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="简历条目不存在")
    return item


@public_router.get("", response_model=ResumeOut)
def read_resume(db: Session = Depends(get_db)) -> ResumeOut:
    stmt = select(ResumeItem).order_by(ResumeItem.sort_order, ResumeItem.id)
    items = list(db.scalars(stmt).all())
    grouped: dict[str, list[ResumeItem]] = {kind: [] for kind in KINDS}
    for item in items:
        if item.kind in grouped:
            grouped[item.kind].append(item)
    return ResumeOut(**{kind: [ResumeItemOut.model_validate(i) for i in grouped[kind]] for kind in KINDS})


@admin_router.get("", response_model=list[ResumeItemOut])
def list_resume_items(
    db: Session = Depends(get_db), _: str = Depends(get_current_admin)
) -> list[ResumeItem]:
    stmt = select(ResumeItem).order_by(ResumeItem.kind, ResumeItem.sort_order, ResumeItem.id)
    return list(db.scalars(stmt).all())


@admin_router.post("", response_model=ResumeItemOut, status_code=status.HTTP_201_CREATED)
def create_resume_item(
    payload: ResumeItemCreate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> ResumeItem:
    data = payload.model_dump()
    data["title"] = data["title"].strip()
    if data["kind"] != "skill":
        data["level"] = None
    item = ResumeItem(**data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@admin_router.put("/{item_id}", response_model=ResumeItemOut)
def update_resume_item(
    item_id: int,
    payload: ResumeItemUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> ResumeItem:
    item = get_item_or_404(db, item_id)
    data = payload.model_dump(exclude_unset=True)
    if "title" in data and data["title"] is not None:
        data["title"] = data["title"].strip()
    for field, value in data.items():
        if field == "level" and value is None:
            item.level = None
        elif value is not None:
            setattr(item, field, value)
    if item.kind != "skill":
        item.level = None
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@admin_router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume_item(
    item_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> None:
    item = get_item_or_404(db, item_id)
    db.delete(item)
    db.commit()
