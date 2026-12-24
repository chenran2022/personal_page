from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import Post
from ..schemas import PostCreate, PostOut, PostUpdate

public_router = APIRouter(prefix="/api/posts", tags=["posts"])
admin_router = APIRouter(prefix="/api/admin/posts", tags=["admin-posts"])


def get_post_or_404(db: Session, post_id: int) -> Post:
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    return post


@public_router.get("", response_model=list[PostOut])
def list_published_posts(
    tag: str | None = Query(default=None, max_length=30),
    db: Session = Depends(get_db),
) -> list[Post]:
    stmt = (
        select(Post)
        .where(Post.is_published.is_(True))
        .order_by(Post.entry_date.desc(), Post.id.desc())
    )
    posts = list(db.scalars(stmt).all())
    if tag:
        target = tag.strip().lower()
        posts = [p for p in posts if target in [t.lower() for t in (p.tags or [])]]
    return posts


@public_router.get("/{post_id}", response_model=PostOut)
def read_published_post(post_id: int, db: Session = Depends(get_db)) -> Post:
    post = get_post_or_404(db, post_id)
    if not post.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    return post


@admin_router.get("", response_model=list[PostOut])
def list_all_posts(
    db: Session = Depends(get_db), _: str = Depends(get_current_admin)
) -> list[Post]:
    stmt = select(Post).order_by(Post.entry_date.desc(), Post.id.desc())
    return list(db.scalars(stmt).all())


@admin_router.post("", response_model=PostOut, status_code=status.HTTP_201_CREATED)
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Post:
    data = payload.model_dump()
    if data.get("entry_date") is None:
        data["entry_date"] = date.today()
    data["title"] = data["title"].strip()
    post = Post(**data)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@admin_router.put("/{post_id}", response_model=PostOut)
def update_post(
    post_id: int,
    payload: PostUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Post:
    post = get_post_or_404(db, post_id)
    data = payload.model_dump(exclude_unset=True)
    if "title" in data and data["title"] is not None:
        data["title"] = data["title"].strip()
    if data.get("entry_date") is None:
        data.pop("entry_date", None)
    for field, value in data.items():
        if value is not None:
            setattr(post, field, value)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@admin_router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> None:
    post = get_post_or_404(db, post_id)
    db.delete(post)
    db.commit()
