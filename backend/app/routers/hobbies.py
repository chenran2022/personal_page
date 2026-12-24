from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import Hobby
from ..schemas import HobbyCreate, HobbyOut, HobbyUpdate

public_router = APIRouter(prefix="/api/hobbies", tags=["hobbies"])
admin_router = APIRouter(prefix="/api/admin/hobbies", tags=["admin-hobbies"])


def get_hobby_or_404(db: Session, hobby_id: int) -> Hobby:
    hobby = db.get(Hobby, hobby_id)
    if hobby is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="兴趣条目不存在")
    return hobby


@public_router.get("", response_model=list[HobbyOut])
def list_hobbies(db: Session = Depends(get_db)) -> list[Hobby]:
    stmt = select(Hobby).order_by(Hobby.sort_order, Hobby.id)
    return list(db.scalars(stmt).all())


@admin_router.get("", response_model=list[HobbyOut])
def list_hobbies_admin(
    db: Session = Depends(get_db), _: str = Depends(get_current_admin)
) -> list[Hobby]:
    return list_hobbies(db)


@admin_router.post("", response_model=HobbyOut, status_code=status.HTTP_201_CREATED)
def create_hobby(
    payload: HobbyCreate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Hobby:
    data = payload.model_dump()
    data["title"] = data["title"].strip()
    hobby = Hobby(**data)
    db.add(hobby)
    db.commit()
    db.refresh(hobby)
    return hobby


@admin_router.put("/{hobby_id}", response_model=HobbyOut)
def update_hobby(
    hobby_id: int,
    payload: HobbyUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Hobby:
    hobby = get_hobby_or_404(db, hobby_id)
    data = payload.model_dump(exclude_unset=True)
    if "title" in data and data["title"] is not None:
        data["title"] = data["title"].strip()
    for field, value in data.items():
        if value is not None:
            setattr(hobby, field, value)
    db.add(hobby)
    db.commit()
    db.refresh(hobby)
    return hobby


@admin_router.delete("/{hobby_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_hobby(
    hobby_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> None:
    hobby = get_hobby_or_404(db, hobby_id)
    db.delete(hobby)
    db.commit()
