import re
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from ..auth import get_current_admin
from ..config import get_settings
from ..schemas import UploadOut

router = APIRouter(prefix="/api/admin/uploads", tags=["admin-uploads"])

settings = get_settings()
ALLOWED_TYPES = {
    "image/jpeg": ("jpg", b"\xff\xd8\xff"),
    "image/png": ("png", b"\x89PNG\r\n\x1a\n"),
    "image/gif": ("gif", b"GIF8"),
    "image/webp": ("webp", b"RIFF"),
    "application/pdf": ("pdf", b"%PDF-"),
}
SAFE_NAME = re.compile(r"^[a-f0-9]{32}\.(jpg|png|gif|webp|pdf)$")


def upload_root() -> Path:
    root = Path(settings.upload_dir)
    root.mkdir(parents=True, exist_ok=True)
    return root


@router.post("", response_model=UploadOut, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    _: str = Depends(get_current_admin),
) -> UploadOut:
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="仅支持 JPG、PNG、GIF、WebP 图片或 PDF 文件",
        )

    max_bytes = settings.max_upload_mb * 1024 * 1024
    content = await file.read(max_bytes + 1)
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件内容为空")
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件不能超过 {settings.max_upload_mb}MB",
        )

    ext, magic = ALLOWED_TYPES[content_type]
    if not content.startswith(magic):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件内容与图片类型不匹配",
        )

    filename = f"{uuid4().hex}.{ext}"
    (upload_root() / filename).write_bytes(content)
    return UploadOut(url=f"/uploads/{filename}")


@router.delete("/{filename}", status_code=status.HTTP_204_NO_CONTENT)
def delete_upload(filename: str, _: str = Depends(get_current_admin)) -> None:
    if not SAFE_NAME.match(filename):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件名不合法")
    target = upload_root() / filename
    if target.is_file():
        target.unlink()
