"""写入兴趣档案的默认卡片（幂等：已存在的同名同层级卡片不会重复创建，也不会覆盖你改过的内容）。

用法（服务器容器内）：
    docker exec -i personal_page-backend-1 python - < backend/scripts/seed_hobbies.py
"""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Hobby

GROUPS = [
    {
        "title": "音乐",
        "category": "MUSIC",
        "emoji": "🎵",
        "description": "耳机里循环的歌单，写代码、发呆和走神时的背景音。",
        "sort_order": 1,
        "children": [],
    },
    {
        "title": "游戏",
        "category": "GAMES",
        "emoji": "🎮",
        "description": "从枪战到开放世界，喜欢在不一样的世界里待一会儿。",
        "sort_order": 2,
        "children": [
            {"title": "穿越火线", "emoji": "🎯", "sort_order": 1},
            {"title": "原神", "emoji": "⚔️", "sort_order": 2},
            {"title": "崩铁", "emoji": "🚂", "sort_order": 3},
            {"title": "明日方舟", "emoji": "🛡️", "sort_order": 4},
            {"title": "终末地", "emoji": "🏗️", "sort_order": 5},
            {"title": "Steam", "emoji": "🕹️", "sort_order": 6},
        ],
    },
    {
        "title": "动漫",
        "category": "ANIME",
        "emoji": "🌸",
        "description": "追过的番、喜欢的角色，和偶尔犯的二次元。",
        "sort_order": 3,
        "children": [],
    },
]


def main() -> None:
    created = 0
    with SessionLocal() as db:
        for group in GROUPS:
            root = db.scalar(
                select(Hobby).where(Hobby.parent_id.is_(None), Hobby.title == group["title"])
            )
            if root is None:
                root = Hobby(
                    title=group["title"],
                    category=group["category"],
                    emoji=group["emoji"],
                    description=group["description"],
                    sort_order=group["sort_order"],
                )
                db.add(root)
                db.flush()
                created += 1
                print(f"新增一级卡片：{group['title']} (#{root.id})")
            for child in group["children"]:
                exists = db.scalar(
                    select(Hobby).where(Hobby.parent_id == root.id, Hobby.title == child["title"])
                )
                if exists is not None:
                    continue
                db.add(
                    Hobby(
                        parent_id=root.id,
                        title=child["title"],
                        emoji=child["emoji"],
                        sort_order=child["sort_order"],
                    )
                )
                created += 1
                print(f"  新增子卡片：{group['title']} / {child['title']}")
        db.commit()
    print(f"完成，本次共新建 {created} 条兴趣卡片。")


if __name__ == "__main__":
    main()
