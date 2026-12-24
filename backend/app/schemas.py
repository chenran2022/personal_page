from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def clean_tags(value: list[str]) -> list[str]:
    seen: list[str] = []
    for raw in value:
        tag = raw.strip()[:30]
        if tag and tag not in seen:
            seen.append(tag)
    if len(seen) > 10:
        raise ValueError("最多只能添加 10 个标签")
    return seen


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AdminInfo(BaseModel):
    username: str


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    tagline: str
    bio: str
    avatar_url: str
    location: str
    email: str
    github_url: str
    resume_url: str
    quote: str
    quote_author: str
    updated_at: datetime


class ProfileUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=80)
    tagline: str | None = Field(default=None, max_length=200)
    bio: str | None = Field(default=None, max_length=5000)
    avatar_url: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=120)
    email: str | None = Field(default=None, max_length=200)
    github_url: str | None = Field(default=None, max_length=300)
    resume_url: str | None = Field(default=None, max_length=500)
    quote: str | None = Field(default=None, max_length=300)
    quote_author: str | None = Field(default=None, max_length=120)


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(default="", max_length=50000)
    entry_date: date | None = None
    mood: str = Field(default="", max_length=40)
    tags: list[str] = Field(default_factory=list)
    cover_url: str = Field(default="", max_length=500)
    is_published: bool = True

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        return clean_tags(value)


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, max_length=50000)
    entry_date: date | None = None
    mood: str | None = Field(default=None, max_length=40)
    tags: list[str] | None = None
    cover_url: str | None = Field(default=None, max_length=500)
    is_published: bool | None = None

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str] | None:
        return clean_tags(value) if value is not None else value


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    entry_date: date
    mood: str
    tags: list[str]
    cover_url: str
    is_published: bool
    created_at: datetime
    updated_at: datetime


ResumeKind = Literal["experience", "education", "project", "skill"]


class ResumeItemBase(BaseModel):
    kind: ResumeKind
    title: str = Field(min_length=1, max_length=200)
    subtitle: str = Field(default="", max_length=200)
    period: str = Field(default="", max_length=100)
    description: str = Field(default="", max_length=5000)
    level: int | None = Field(default=None, ge=0, le=100)
    tags: list[str] = Field(default_factory=list)
    link: str = Field(default="", max_length=500)
    sort_order: int = Field(default=0, ge=-9999, le=9999)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        return clean_tags(value)


class ResumeItemCreate(ResumeItemBase):
    pass


class ResumeItemUpdate(BaseModel):
    kind: ResumeKind | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    subtitle: str | None = Field(default=None, max_length=200)
    period: str | None = Field(default=None, max_length=100)
    description: str | None = Field(default=None, max_length=5000)
    level: int | None = Field(default=None, ge=0, le=100)
    tags: list[str] | None = None
    link: str | None = Field(default=None, max_length=500)
    sort_order: int | None = Field(default=None, ge=-9999, le=9999)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str] | None:
        return clean_tags(value) if value is not None else value


class ResumeItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: ResumeKind
    title: str
    subtitle: str
    period: str
    description: str
    level: int | None
    tags: list[str]
    link: str
    sort_order: int
    created_at: datetime
    updated_at: datetime


class ResumeOut(BaseModel):
    experience: list[ResumeItemOut]
    education: list[ResumeItemOut]
    project: list[ResumeItemOut]
    skill: list[ResumeItemOut]


class HobbyBase(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    parent_id: int | None = None
    category: str = Field(default="", max_length=60)
    description: str = Field(default="", max_length=3000)
    emoji: str = Field(default="", max_length=16)
    image_url: str = Field(default="", max_length=500)
    link: str = Field(default="", max_length=500)
    sort_order: int = Field(default=0, ge=-9999, le=9999)


class HobbyCreate(HobbyBase):
    pass


class HobbyUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    parent_id: int | None = None
    category: str | None = Field(default=None, max_length=60)
    description: str | None = Field(default=None, max_length=3000)
    emoji: str | None = Field(default=None, max_length=16)
    image_url: str | None = Field(default=None, max_length=500)
    link: str | None = Field(default=None, max_length=500)
    sort_order: int | None = Field(default=None, ge=-9999, le=9999)


class HobbyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    parent_id: int | None = None
    title: str
    category: str
    description: str
    emoji: str
    image_url: str
    link: str
    sort_order: int
    created_at: datetime
    updated_at: datetime


class NoteBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(default="", max_length=60)
    summary: str = Field(default="", max_length=300)
    content: str = Field(default="", max_length=2_000_000)
    tags: list[str] = Field(default_factory=list)
    attachment_url: str = Field(default="", max_length=500)
    attachment_name: str = Field(default="", max_length=200)
    sort_order: int = Field(default=0, ge=-9999, le=9999)
    is_published: bool = True

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        return clean_tags(value)


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, max_length=60)
    summary: str | None = Field(default=None, max_length=300)
    content: str | None = Field(default=None, max_length=2_000_000)
    tags: list[str] | None = None
    attachment_url: str | None = Field(default=None, max_length=500)
    attachment_name: str | None = Field(default=None, max_length=200)
    sort_order: int | None = Field(default=None, ge=-9999, le=9999)
    is_published: bool | None = None

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str] | None:
        return clean_tags(value) if value is not None else value


class NoteSummaryOut(BaseModel):
    """列表用：不带正文，减小响应体积。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    summary: str
    tags: list[str]
    attachment_url: str
    attachment_name: str
    sort_order: int
    is_published: bool
    created_at: datetime
    updated_at: datetime


class NoteOut(NoteSummaryOut):
    content: str


class UploadOut(BaseModel):
    url: str
