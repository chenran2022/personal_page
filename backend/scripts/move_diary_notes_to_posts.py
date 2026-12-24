"""把学习笔记里来自「日志」目录的随笔迁移到日常记录（posts），并从 notes 中删除。

幂等：已经存在同名日常记录时不会重复创建；重复运行只会清理残留的笔记。
用法（服务器容器内）：
    docker exec -i personal_page-backend-1 python - < backend/scripts/move_diary_notes_to_posts.py
"""

import re
from datetime import timedelta, timezone

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Note, Post

LOCAL_TZ = timezone(timedelta(hours=8))


def markdown_to_text(md: str) -> str:
    """把笔记里的 Markdown 转成日常记录使用的纯文本，避免 #、** 等符号直接露出来。"""
    text = (md or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: m.group(1) if m.group(1) == m.group(2) else f"{m.group(1)}（{m.group(2)}）",
        text,
    )
    text = re.sub(r"^\s*```.*$", "", text, flags=re.MULTILINE)

    lines = []
    for line in text.split("\n"):
        line = re.sub(r"^\s{0,3}#{1,6}\s*", "", line)  # 标题符号
        line = re.sub(r"^\s{0,3}>\s?", "", line)  # 引用符号
        line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)  # 粗体
        line = re.sub(r"__(.+?)__", r"\1", line)
        line = re.sub(r"~~(.+?)~~", r"\1", line)
        line = re.sub(r"`([^`]+)`", r"\1", line)  # 行内代码
        lines.append(line.rstrip())

    result = "\n".join(lines)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def main() -> None:
    moved = 0
    with SessionLocal() as db:
        notes = list(
            db.scalars(
                select(Note).where(Note.source_path.like("日志/%")).order_by(Note.id)
            ).all()
        )
        if not notes:
            print("没有需要迁移的日志笔记（可能已经迁移过了）。")
            return
        for note in notes:
            entry_date = note.created_at.astimezone(LOCAL_TZ).date()
            tags = [tag for tag in (note.tags or []) if tag != "随笔"]
            existing = db.scalar(select(Post).where(Post.title == note.title))
            if existing is None:
                post = Post(
                    title=note.title,
                    content=markdown_to_text(note.content),
                    entry_date=entry_date,
                    mood="",
                    tags=tags,
                    cover_url="",
                    is_published=note.is_published,
                )
                db.add(post)
                print(f"迁入日常记录：{note.title}（{entry_date}，{len(post.content)} 字）")
            else:
                print(f"日常记录里已有同名记录，跳过创建：{note.title}")
            db.delete(note)
            moved += 1
        db.commit()
    print(f"完成，共从学习笔记移除 {moved} 篇日志类笔记。")


if __name__ == "__main__":
    main()
