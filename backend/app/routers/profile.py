from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import Profile
from ..schemas import ProfileOut, ProfileUpdate

router = APIRouter(prefix="/api", tags=["profile"])


def get_or_create_profile(db: Session) -> Profile:
    profile = db.get(Profile, 1)
    if profile is None:
        profile = Profile(
            id=1,
            quote="每一次记录，都是给未来自己的小小礼物。",
            quote_author="— personal archive",
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("/profile", response_model=ProfileOut)
def read_profile(db: Session = Depends(get_db)) -> Profile:
    return get_or_create_profile(db)


@router.put("/admin/profile", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_admin),
) -> Profile:
    profile = get_or_create_profile(db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(profile, field, value.strip() if isinstance(value, str) else value)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile
