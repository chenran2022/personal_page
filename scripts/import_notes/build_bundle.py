"""把本地笔记目录整理成可导入本站的「笔记资源包」。

用法（在项目根目录执行，需要 Pillow）：
    python scripts/import_notes/build_bundle.py --source "D:/文件/笔记" --out .local/notes_bundle

产出目录结构：
    .local/notes_bundle/
        notes.json                 每篇笔记的标题、分类、正文（Markdown）等
        uploads/notes/<slug>/...   笔记引用的图片（压缩成 webp）和附件

设计要点：
1. Markdown 里的本地图片路径会被改写成 /uploads/notes/... ，
   这样前端拿到的正文可以直接上线显示，不依赖本机路径。
2. 图片统一压缩（最长边 1600px、webp 质量 82），避免把几百 MB 截图原样传到服务器。
3. 每篇笔记带 source_path（相对笔记目录的路径），服务器端按它 upsert，重复导入不会产生重复数据。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

# Windows / macOS 上 PIL 打开超大截图时给个上限，避免被当成异常图片
Image.MAX_IMAGE_PIXELS = 80_000_000

RASTER_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
KEEP_EXTS = {".gif", ".svg"}

# ---------------------------------------------------------------------------
# 要导入的笔记清单：source 为相对笔记根目录的路径
# ---------------------------------------------------------------------------
NOTES: list[dict] = [
    {
        "source": "FastAPI/FastAPI从入门到实战.md",
        "title": "FastAPI 从入门到实战",
        "category": "FastAPI",
        "tags": ["FastAPI", "Python", "Web"],
        "summary": "按黑马程序员课程主线整理：路由与参数、依赖注入、SQLAlchemy 异步 ORM 增删改查，再到头条项目实战。",
    },
    {
        "source": "FastAPI/2027版 FastAPI Python web开发 视频教程 课件.md",
        "title": "FastAPI 课程课件笔记",
        "category": "FastAPI",
        "tags": ["FastAPI", "Python"],
        "summary": "视频教程配套课件整理，按章节记录 FastAPI 的知识点与示例代码。",
    },
    {
        "source": "python/py.md",
        "title": "Python 基础语法笔记",
        "category": "Python",
        "tags": ["Python", "基础语法"],
        "summary": "从环境、变量、数据类型到函数、面向对象和文件操作，按章节整理的 Python 入门笔记。",
    },
    {
        "source": "python/Python异步编程.md",
        "title": "Python 异步编程",
        "category": "Python",
        "tags": ["Python", "异步", "asyncio"],
        "summary": "协程、事件循环、async/await 与异步并发相关的学习记录。",
    },
    {
        "source": "React/React19+TypeScript 基础进阶与实战完全指南.md",
        "title": "React 19 + TypeScript 基础进阶与实战完全指南",
        "category": "React",
        "tags": ["React", "TypeScript", "前端"],
        "summary": "从组件化、Hooks、状态管理到路由、数据请求与性能优化的 React 19 系统课程笔记。",
    },
    {
        "source": "Next.js/Next.js基础.md",
        "title": "Next.js 基础笔记",
        "category": "Next.js",
        "tags": ["Next.js", "React", "前端"],
        "summary": "Next.js 基础概念与常用写法整理。",
    },
    {
        "source": "C++/c++.md",
        "title": "C++ 核心语法与 STL 笔记",
        "category": "C++",
        "tags": ["C++", "STL"],
        "summary": "unordered_map、vector 等 STL 容器的用法、区别与常见坑点整理。",
        "attachments": [{"path": "C++/蓝桥杯C++.docx", "name": "蓝桥杯C++.docx"}],
    },
    {
        "source": "leetcode/Leetcode刷题心得：.md",
        "title": "LeetCode 刷题心得",
        "category": "LeetCode",
        "tags": ["LeetCode", "算法"],
        "summary": "刷题过程中的思路总结与题型分类记录。",
    },
    {
        "source": "AI/codex/命令.md",
        "title": "Codex CLI 命令速查",
        "category": "AI 工具",
        "tags": ["Codex", "AI 编程", "CLI"],
        "summary": "Codex CLI 的启动参数、斜杠命令与常用操作速查手册。",
    },
    {
        "source": "AI视频/AI视频.md",
        "title": "AI 视频制作笔记",
        "category": "AI 视频",
        "tags": ["AI 视频", "分镜", "提示词"],
        "summary": "从故事脚本、分镜、生图三视图到生成视频的流程与提示词记录。",
    },
    {
        "source": "blender/blender教程.md",
        "title": "Blender 入门教程",
        "category": "Blender",
        "tags": ["Blender", "3D"],
        "summary": "Blender 基础操作与建模流程的图文笔记。",
    },
    {
        "source": "Typora.md",
        "title": "Typora 使用笔记",
        "category": "开发工具",
        "tags": ["Typora", "Markdown"],
        "summary": "Typora 的 Markdown 语法与使用技巧整理。",
        "attachments": [{"path": "Typora.pdf", "name": "Typora 使用教程.pdf"}],
    },
    {
        "source": "准备实习/langchain/LangChain.md",
        "title": "LangChain 学习笔记",
        "category": "实习准备",
        "tags": ["LangChain", "大模型", "Agent"],
        "summary": "LangChain 生态、核心抽象与常用组件的学习笔记。",
    },
    {
        "source": "准备实习/langgraph/LangGraph.md",
        "title": "LangGraph 学习笔记",
        "category": "实习准备",
        "tags": ["LangGraph", "大模型", "Agent"],
        "summary": "LangGraph 状态机、工作流与多 Agent 编排的学习笔记。",
    },
    {
        "source": "准备实习/DevFlow AI/ChatGPT对话记录.md",
        "title": "DevFlow AI 学习对话记录",
        "category": "实习准备",
        "tags": ["DevFlow", "项目", "AI 编程"],
        "summary": "学习 DevFlow AI 项目过程中的对话记录与问题梳理。",
    },
    {
        "source": "准备实习/DevFlow AI/DevFlow.md",
        "title": "DevFlow AI 项目知识库",
        "category": "实习准备",
        "tags": ["DevFlow", "项目", "Agent"],
        "summary": "DevFlow AI 多智能体研发协作项目的完整知识点整理（原文含版权声明，默认不在前台公开）。",
        # 原文档声明「仅供个人学习，严禁公开分享」，所以默认存为草稿，只留在后台
        "is_published": False,
    },
    {
        "source": "日志/感想.md",
        "title": "看视频的感想",
        "category": "随笔",
        "tags": ["随笔", "思考"],
        "summary": "看视频时记下的一些关于成长、选择和 AI 时代的思考。",
    },
    {
        "source": "日志/日记.md",
        "title": "日记",
        "category": "随笔",
        "tags": ["日记"],
        "summary": "从 2026 年 4 月起断断续续记下的日记。",
    },
    {
        "source": "日志/动漫感情笔录.md",
        "title": "动漫感情笔录",
        "category": "随笔",
        "tags": ["动漫", "随笔"],
        "summary": "看动漫时记下的几句感想。",
    },
    {
        "source": "日志/问题.md",
        "title": "记下的问题",
        "category": "随笔",
        "tags": ["随笔", "问题"],
        "summary": "平时随手记下的几个问题。",
    },
    # ---------- 只有附件、没有 Markdown 正文的资料 ----------
    {
        "source": "Milvus使用指南.pdf",
        "title": "Milvus 使用指南",
        "category": "AI 工具",
        "tags": ["Milvus", "向量数据库"],
        "summary": "Milvus 向量数据库的使用指南 PDF。",
    },
    {
        "source": "conda使用指南/尚硅谷-conda使用指南.pdf",
        "title": "Conda 使用指南（尚硅谷）",
        "category": "开发工具",
        "tags": ["Conda", "Python", "环境管理"],
        "summary": "Conda 环境管理使用指南 PDF。",
    },
    {
        "source": "leetcode/BAT霜神Leetcode刷题笔记.pdf",
        "title": "BAT 霜神 LeetCode 刷题笔记",
        "category": "LeetCode",
        "tags": ["LeetCode", "算法"],
        "summary": "高频算法题分类与题解整理（PDF，24MB）。",
    },
    {
        "source": "leetcode/谷歌高畅Leetcode刷题笔记.pdf",
        "title": "谷歌高畅 LeetCode 刷题笔记",
        "category": "LeetCode",
        "tags": ["LeetCode", "算法"],
        "summary": "按专题整理的 LeetCode 题解笔记（PDF）。",
    },
    {
        "source": "opencv/EKF.pdf",
        "title": "EKF 扩展卡尔曼滤波",
        "category": "OpenCV 视觉",
        "tags": ["EKF", "视觉", "RoboMaster"],
        "summary": "扩展卡尔曼滤波在视觉中的使用资料（PDF）。",
    },
    {
        "source": "opencv/视觉电控无敌爆炸大考核.pdf",
        "title": "视觉电控考核资料",
        "category": "OpenCV 视觉",
        "tags": ["RoboMaster", "视觉", "电控"],
        "summary": "视觉与电控组考核复习资料（PDF）。",
    },
    {
        "source": "opencv/视觉电控无敌爆炸大考核V1.1.pdf",
        "title": "视觉电控考核资料 V1.1",
        "category": "OpenCV 视觉",
        "tags": ["RoboMaster", "视觉", "电控"],
        "summary": "视觉与电控组考核复习资料 V1.1（PDF）。",
    },
    {
        "source": "opencv/2024RM视觉技术文档.docx",
        "title": "2024 RoboMaster 视觉技术文档",
        "category": "OpenCV 视觉",
        "tags": ["RoboMaster", "视觉", "调试"],
        "summary": "2024 赛季视觉组调试经验与技术文档（Word）。",
    },
    {
        "source": "opencv/Doc1.docx",
        "title": "计算机硬件基础：CPU 与存储器",
        "category": "OpenCV 视觉",
        "tags": ["计算机基础", "硬件"],
        "summary": "CPU、存储器等计算机硬件基础知识整理（Word）。",
    },
    {
        "source": "opencv/大一c++ (1).docx",
        "title": "C++ 编程练习题",
        "category": "C++",
        "tags": ["C++", "练习"],
        "summary": "大一阶段的 C++ 编程练习题与解答（Word）。",
    },
]

ATTACHMENT_EXTS = {".pdf", ".docx", ".pptx"}
MD_IMAGE_RE = re.compile(r"(!\[[^\]]*\]\()([^)]+)(\))")
HTML_IMG_SRC_RE = re.compile(r"(<img\b[^>]*?\bsrc=)([\"'])([^\"']+)\2", re.IGNORECASE)


def split_md_target(raw: str) -> str:
    """从 Markdown 图片括号里的内容取出路径，去掉可选的 "标题" 和 <> 包裹。"""
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")].strip()
    match = re.match(r"^(.*?)(?:\s+(?:\"[^\"]*\"|'[^']*'))?$", target)
    return (match.group(1) if match else target).strip()


def resolve_local_ref(ref: str, md_path: Path, root: Path) -> Path | None:
    """把笔记里写的图片/附件路径解析成真实存在的本地文件。"""
    raw = split_md_target(ref).replace("\\", "/")
    if raw.lower().startswith("file:///"):
        raw = raw[8:]
    raw = unquote(raw)
    if not raw or re.match(r"^(https?:|data:|mailto:|#)", raw, re.IGNORECASE):
        return None
    if re.match(r"^[A-Za-z]:/", raw):
        candidate = Path(raw)
    else:
        candidate = (md_path.parent / raw).resolve()
    try:
        candidate.resolve().relative_to(root.resolve())
    except ValueError:
        # 指向笔记目录之外的文件（比如别的盘符）不处理
        return None
    return candidate if candidate.is_file() else None


def slug_for_note(source: str, used: set[str]) -> str:
    stem = Path(source).stem
    ascii_part = re.sub(r"[^a-zA-Z0-9]+", "-", stem).strip("-").lower() or "note"
    digest = hashlib.sha1(source.encode("utf-8")).hexdigest()[:6]
    slug = f"{ascii_part[:32]}-{digest}"
    index = 2
    while slug in used:
        slug = f"{ascii_part[:32]}-{digest}-{index}"
        index += 1
    used.add(slug)
    return slug


def compress_image(src: Path, dest_dir: Path, digest: str) -> tuple[str, int]:
    """把图片压缩成 webp（gif / svg 原样复制），返回 (扩展名, 输出字节数)。"""
    ext = src.suffix.lower()
    if ext in KEEP_EXTS:
        dest = dest_dir / f"{digest}{ext}"
        if not dest.exists():
            shutil.copyfile(src, dest)
        return ext, dest.stat().st_size

    dest = dest_dir / f"{digest}.webp"
    if not dest.exists():
        with Image.open(src) as image:
            image.load()
            if getattr(image, "is_animated", False):
                # 动图原样保留，避免只截到第一帧
                dest = dest_dir / f"{digest}{ext if ext in RASTER_EXTS else '.gif'}"
                shutil.copyfile(src, dest)
                return dest.suffix, dest.stat().st_size
            frame = image.convert("RGBA" if image.mode in ("RGBA", "LA", "P") else "RGB")
            frame.thumbnail((1600, 4000), Image.LANCZOS)
            frame.save(dest, "WEBP", quality=82, method=4)
    return ".webp", dest.stat().st_size


def build_summary(text: str) -> str:
    cleaned = re.sub(r"```[\s\S]*?```|~~~[\s\S]*?~~~", " ", text)
    cleaned = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", cleaned)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"^\s{0,3}#{1,6}\s.*$", " ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cleaned)
    cleaned = re.sub(r"^\s*[-*+]\s+", " ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^\s*\d+\.\s+", " ", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"[`*_>#~\[\]()|]", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:118] + "…" if len(cleaned) > 120 else cleaned


def iso_from_mtime(path: Path) -> str:
    ts = path.stat().st_mtime
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat().replace("+00:00", "Z")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成学习笔记导入包")
    parser.add_argument("--source", default="D:/文件/笔记", help="原始笔记文件夹")
    parser.add_argument("--out", required=True, help="输出目录（会被清空重建）")
    args = parser.parse_args()

    root = Path(args.source).resolve()
    out = Path(args.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    uploads_root = out / "uploads" / "notes"
    uploads_root.mkdir(parents=True, exist_ok=True)

    used_slugs: set[str] = set()
    bundle: list[dict] = []
    total_assets = 0
    total_bytes = 0
    report: list[str] = []

    def export_asset(src: Path, slug: str, uploads_dir: Path):
        nonlocal total_assets, total_bytes
        rel_key = src.relative_to(root).as_posix()
        digest = hashlib.sha1(rel_key.encode("utf-8")).hexdigest()[:14]
        ext = src.suffix.lower()
        if ext in ATTACHMENT_EXTS:
            target_name = f"{digest}{ext}"
            dest = uploads_dir / target_name
            if not dest.exists():
                shutil.copyfile(src, dest)
            size = dest.stat().st_size
        else:
            ext, size = compress_image(src, uploads_dir, digest)
            target_name = f"{digest}{ext}"
        total_assets += 1
        total_bytes += size
        return f"/uploads/notes/{slug}/{target_name}"

    for note in NOTES:
        source_rel = note["source"]
        src = root / source_rel
        if not src.is_file():
            report.append(f"[跳过] 找不到文件：{source_rel}")
            continue

        slug = slug_for_note(source_rel, used_slugs)
        uploads_dir = uploads_root / slug
        uploads_dir.mkdir(parents=True, exist_ok=True)

        ext = src.suffix.lower()
        content = ""
        missing: list[str] = []
        attachments = list(note.get("attachments", []))

        if ext == ".md":
            text = src.read_text(encoding="utf-8", errors="replace")

            def replace_md_image(match: re.Match) -> str:
                ref = match.group(2)
                found = resolve_local_ref(ref, src, root)
                if not found or found.suffix.lower() not in (RASTER_EXTS | KEEP_EXTS):
                    return match.group(0)
                if found.suffix.lower() not in (RASTER_EXTS | KEEP_EXTS):
                    return match.group(0)
                url = export_asset(found, slug, uploads_dir)
                return f"{match.group(1)}{url}{match.group(3)}"

            def replace_html_src(match: re.Match) -> str:
                ref = match.group(3)
                found = resolve_local_ref(ref, src, root)
                if not found or found.suffix.lower() not in (RASTER_EXTS | KEEP_EXTS):
                    return match.group(0)
                url = export_asset(found, slug, uploads_dir)
                return f"{match.group(1)}{match.group(2)}{url}{match.group(2)}"

            text = MD_IMAGE_RE.sub(replace_md_image, text)
            text = HTML_IMG_SRC_RE.sub(replace_html_src, text)
            content = text

            # 统计仍然指向本地但没被改写的图片引用，方便排查
            for ref in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
                resolved = resolve_local_ref(ref, src, root)
                if resolved is not None:
                    missing.append(ref)
        elif ext in ATTACHMENT_EXTS:
            attachments.insert(0, {"path": source_rel, "name": src.name})
        else:
            report.append(f"[跳过] 不支持的文件类型：{source_rel}")
            continue

        if ext == ".md" and not content.strip() and not attachments:
            report.append(f"[跳过] 空文件：{source_rel}")
            continue

        attachment_url = ""
        attachment_name = ""
        if attachments:
            main_attachment = attachments[0]
            att_path = root / main_attachment["path"]
            if att_path.is_file():
                attachment_url = export_asset(att_path, slug, uploads_dir)
                attachment_name = main_attachment.get("name") or att_path.name
            else:
                report.append(f"[警告] 附件不存在：{main_attachment['path']}")

        summary = note.get("summary") or build_summary(content)
        bundle.append(
            {
                "source_path": source_rel,
                "title": note["title"],
                "category": note.get("category", ""),
                "summary": summary,
                "content": content,
                "tags": note.get("tags", []),
                "attachment_url": attachment_url,
                "attachment_name": attachment_name,
                "sort_order": note.get("sort_order", 0),
                "is_published": note.get("is_published", True),
                "created_at": iso_from_mtime(src),
                "updated_at": iso_from_mtime(src),
            }
        )
        report.append(
            f"[OK] {note['title']}  ({source_rel})  "
            f"正文 {len(content)} 字符, 附件 {'有' if attachment_url else '无'}, 未处理本地图片 {len(missing)}"
        )

    (out / "notes.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(report))
    print(f"\n共生成 {len(bundle)} 篇笔记，资源文件 {total_assets} 个，合计 {total_bytes / 1024 / 1024:.1f} MB")
    print(f"输出目录：{out}")


if __name__ == "__main__":
    main()
