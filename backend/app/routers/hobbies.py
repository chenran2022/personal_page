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


def validate_parent(db: Session, parent_id: int | None, hobby_id: int | None = None) -> None:
    """只允许两级结构：一级分类卡片（音乐 / 游戏 / 动漫）下面挂子卡片。"""
    if parent_id is None:
        return
    if hobby_id is not None and parent_id == hobby_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能把卡片归到它自己下面")
    parent = db.get(Hobby, parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="所属分类不存在")
    if parent.parent_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="子卡片不能作为所属分类（最多两级）"
        )
    if hobby_id is not None:
        has_child = db.scalar(select(Hobby.id).where(Hobby.parent_id == hobby_id).limit(1))
        if has_child is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="这个卡片下还有子卡片，不能再归到其他分类下",
            )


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
    validate_parent(db, data.get("parent_id"))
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
    if "parent_id" in data:
        validate_parent(db, data["parent_id"], hobby_id)
        # parent_id 允许显式传 null，表示取消归属变成一级卡片
        hobby.parent_id = data.pop("parent_id")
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
    children = list(db.scalars(select(Hobby).where(Hobby.parent_id == hobby_id)).all())
    for child in children:
        db.delete(child)
    db.delete(hobby)
    db.commit()
