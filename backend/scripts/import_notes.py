"""把 build_bundle.py 生成的 notes.json 导入数据库（按 source_path 幂等 upsert）。

在服务器上执行（脚本通过 stdin 传给容器即可，不需要重新构建镜像）：
    sudo docker cp notes.json personal_page-backend-1:/tmp/notes.json
    sudo docker exec -i personal_page-backend-1 python - /tmp/notes.json < backend/scripts/import_notes.py

重复执行只会更新已存在的笔记（按 source_path 匹配），不会重复插入。
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Note

FIELDS = (
    "title",
    "category",
    "summary",
    "content",
    "tags",
    "attachment_url",
    "attachment_name",
    "sort_order",
    "is_published",
)


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("用法：python import_notes.py <notes.json 路径>")

    payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    db = SessionLocal()
    created = updated = 0
    try:
        for item in payload:
            source_path = item.get("source_path") or f"manual:{item.get('title', '')}"
            note = db.scalar(select(Note).where(Note.source_path == source_path))
            data = {field: item.get(field) for field in FIELDS}
            data["tags"] = data["tags"] or []
            data["sort_order"] = int(data["sort_order"] or 0)
            data["is_published"] = bool(data["is_published"])
            for text_field in ("category", "summary", "content", "attachment_url", "attachment_name"):
                data[text_field] = (data[text_field] or "").strip() if text_field != "content" else (data[text_field] or "")

            created_at = parse_datetime(item.get("created_at"))
            updated_at = parse_datetime(item.get("updated_at"))

            if note is None:
                note = Note(source_path=source_path, **data)
                if created_at:
                    note.created_at = created_at
                if updated_at:
                    note.updated_at = updated_at
                db.add(note)
                created += 1
            else:
                for field, value in data.items():
                    setattr(note, field, value)
                if updated_at:
                    note.updated_at = updated_at
                db.add(note)
                updated += 1
        db.commit()
    finally:
        db.close()

    print(f"导入完成：新增 {created} 篇，更新 {updated} 篇，共 {len(payload)} 篇")


if __name__ == "__main__":
    main()
