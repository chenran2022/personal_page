# 我的小小宇宙 · Personal Page

二次元卡片风格的个人主页全栈项目：展示个人介绍、日常记录、学习笔记、面试简历与兴趣档案，并提供单管理员后台维护内容。

技术栈：**Vue 3 + TypeScript + Vite｜FastAPI + SQLAlchemy 2.0｜PostgreSQL｜JWT 单管理员登录｜本地图片存储｜Docker Compose**

## 功能

- **首页**：头像、昵称、签名、简介、联系方式、引言与四个入口卡片（实时显示内容数量）；右下角有背景音乐按钮（《所念皆星河》，可随时暂停/继续）
- **日常记录**：按日期倒序的时间线，支持标签筛选、封面图与详情页；未公开的内容只保存在后台草稿中
- **学习笔记**：顶部按主题分成「编程语言 / 后端开发 / 前端开发 / 算法刷题 / AI 与大模型 / 视觉与硬件 / 开发工具」分类卡片，卡片内可直接点开笔记，点击卡片筛选下方笔记列表；支持关键词搜索；详情页把 Markdown 渲染成带代码高亮、表格和图片的排版，支持附 PDF/Word 等附件在线预览或下载
- **面试简历**：工作经历、项目经历、教育背景时间线 + 技能清单（可选熟练度进度条）；上传 PDF 简历后支持在线预览与下载
- **兴趣档案**：支持两级卡片——一级分类（音乐、游戏、动漫）下可挂子卡片（如游戏里的 CF、原神、崩铁、明日方舟、终末地、Steam），支持配图或 Emoji 图标与外部链接
- **管理后台 `/admin`**：账号密码登录后管理个人资料、日常记录、学习笔记、简历条目、兴趣档案，支持 Markdown 预览、图片与 PDF 附件上传
- **响应式布局**：桌面与手机端均已适配

> 首次启动时个人资料与内容均为空白占位，前台会展示默认文案和友好的空状态。登录 `/admin` 后填入昵称、头像、简历、日记与兴趣即可。

## 目录结构

```text
personal_page/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── main.py          # 应用入口、启动建表、静态文件挂载
│   │   ├── config.py        # 环境变量配置
│   │   ├── database.py      # SQLAlchemy 引擎与会话
│   │   ├── models.py        # Profile / Post / Note / ResumeItem / Hobby
│   │   ├── schemas.py       # Pydantic 请求与响应模型
│   │   ├── auth.py          # JWT 与管理员校验
│   │   └── routers/         # auth / profile / posts / notes / resume / hobbies / uploads
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # Vue 3 + TypeScript 前端
│   ├── src/
│   │   ├── views/           # 首页、日常记录、学习笔记、简历、兴趣、管理后台
│   │   ├── admin/           # 后台五个管理面板
│   │   ├── components/      # 导航、页脚、空状态、图片上传
│   │   ├── api.ts           # 接口封装
│   │   ├── markdown.ts      # Markdown 渲染 + 代码高亮 + XSS 过滤
│   │   ├── router.ts        # 路由
│   │   └── style.css        # 全局样式
│   ├── Dockerfile           # 本地开发（Vite dev server）
│   ├── Dockerfile.prod      # 生产构建（Nginx 托管 + 反向代理）
│   └── nginx.conf
├── deploy/Caddyfile.example # 可选：HTTPS 反向代理示例
├── scripts/import_notes/    # 本地笔记目录 → 导入资源包（Markdown + 压缩图片）
├── uploads/                 # 本地上传图片目录（git 忽略内容）
├── docker-compose.yml       # 本地开发编排
├── docker-compose.prod.yml  # 生产编排
└── .env.example
```

## 本地运行（Docker）

前置：已安装并启动 Docker Desktop（容器使用 Linux 模式）。

```bash
# 1. 准备环境变量（已有 .env 可跳过）
cp .env.example .env
# 必填：POSTGRES_PASSWORD、ADMIN_USERNAME、ADMIN_PASSWORD、JWT_SECRET
# 可选：JWT_EXPIRE_HOURS、CORS_ORIGINS、MAX_UPLOAD_MB、WEB_PORT
# DATABASE_URL 由 compose 根据 POSTGRES_* 自动拼接，不需要手写
# 代码里不保存任何真实账号密码；仍是 change-me 等示例占位符会在启动时报错

# 2. 构建并启动
docker compose up -d --build

# 3. 查看运行状态与日志
docker compose ps
docker compose logs -f backend
```

- 前台：<http://localhost:5173>
- 管理后台：<http://localhost:5173/admin>（使用 `.env` 中的 `ADMIN_USERNAME` / `ADMIN_PASSWORD` 登录）
- API 文档：<http://localhost:8000/docs>

本地开发时前端代码以卷挂载方式热更新；如果修改了 `package.json` 或依赖，执行 `docker compose up -d --build frontend` 重建镜像。

常见命令：

```bash
docker compose stop          # 停止但保留数据
docker compose down          # 停止并删除容器（数据库数据仍保留在卷中）
docker compose down -v       # 连同数据库数据一起清空（慎用，不可恢复）
```

### 环境变量说明

完整模板和注释见 `.env.example`，前端变量见 `frontend/.env.example`。

| 变量 | 是否必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `POSTGRES_DB` / `POSTGRES_USER` | 否 | `personal_page` / `personal` | 数据库名与用户名 |
| `POSTGRES_PASSWORD` | **是** | — | 数据库密码，建议只用字母数字（会拼进 `DATABASE_URL`） |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | **是** | — | 后台登录账号密码 |
| `JWT_SECRET` | **是** | — | 登录令牌签名密钥，用 `openssl rand -hex 32` 生成 |
| `JWT_EXPIRE_HOURS` | 否 | `12` | 登录状态有效小时数 |
| `CORS_ORIGINS` | 否 | `http://localhost:5173` | 允许跨域访问 API 的来源，逗号分隔 |
| `MAX_UPLOAD_MB` | 否 | `5` | 单张图片上限（MB） |
| `WEB_PORT` | 否 | `8080` | 生产编排前端容器映射到宿主机的端口，Caddy / Nginx 反代到 `127.0.0.1:${WEB_PORT}` |
| `WEB_BIND` | 否 | `127.0.0.1` | 生产编排前端端口绑定的地址：默认仅本机可访问（由 Caddy 对外提供 HTTPS）；不使用反代、直接对外提供 HTTP 时设为 `0.0.0.0` 并配合 `WEB_PORT=80` |
| `VITE_PROXY_TARGET` | 否 | `http://backend:8000` | 仅前端开发容器：Vite 代理到后端的地址 |
| `VITE_API_BASE` | 否 | 空（同源相对路径） | 仅前端构建：前后端不同域时的 API 地址 |

`DATABASE_URL`、`UPLOAD_DIR` 由 compose 自动注入，不需要写进 `.env`。`.env` 和 `.env.local` 已被 `.gitignore`、`.dockerignore` 排除，不会提交也不会打进镜像。

## 不使用 Docker 的本地开发（可选）

需要本机已有 PostgreSQL，并在项目根目录准备好 `.env`（其余变量会被后端自动读取；本地直连数据库时还需额外设置 `DATABASE_URL`，主机名指向 `localhost`）。

```bash
# 后端
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
set DATABASE_URL=postgresql+psycopg://personal:你的密码@localhost:5432/personal_page   # PowerShell 用 $env:DATABASE_URL="..."
uvicorn app.main:app --reload --port 8000

# 前端（新终端）
cd frontend
npm install
npm run dev
```

Vite 默认把 `/api` 和 `/uploads` 代理到 `http://localhost:8000`，可用环境变量 `VITE_PROXY_TARGET` 覆盖。`npm run build` 会先执行 `vue-tsc` 类型检查再构建。

## 后台使用说明

- 登录后共有五个标签页：**个人资料 / 日常记录 / 学习笔记 / 简历 / 兴趣档案**。
- 图片上传支持 JPG、PNG、GIF、WebP，单张默认最大 5MB（可用 `MAX_UPLOAD_MB` 调整）；文件保存在 `uploads/` 目录，通过 `/uploads/...` 访问。
- 「个人资料」里可上传简历 PDF（最大 5MB）。保存后简历页会出现完整版 PDF 的在线预览与下载按钮；更新 PDF 后在后台点「保存资料」才会同步到前台。
- 日常记录取消勾选「立即公开」会保存为草稿，前台列表和详情页都不可见。
- 简历与兴趣条目通过「排序」数字控制顺序，数字越小越靠前。
- 「学习笔记」支持 Markdown 编辑与预览；正文里可用 `## 标题`、代码块、表格，附件支持上传 PDF/图片或填写外链。取消勾选「立即公开」即为草稿。Markdown 渲染使用 `marked` + `highlight.js`，并经 `DOMPurify` 过滤脚本。
- 管理员账号、密码、JWT 密钥均来自 `.env`，修改后需重启后端容器生效：`docker compose up -d backend`。

## API 一览

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/health` | 公开 | 健康检查（含数据库连通性） |
| POST | `/api/auth/login` | 公开 | 管理员登录，返回 JWT |
| GET | `/api/auth/me` | 管理员 | 当前登录管理员 |
| GET | `/api/profile` | 公开 | 个人资料 |
| PUT | `/api/admin/profile` | 管理员 | 更新个人资料 |
| GET | `/api/posts` | 公开 | 已公开的日常记录，支持 `?tag=标签` 筛选 |
| GET | `/api/posts/{id}` | 公开 | 已公开的记录详情 |
| GET / POST | `/api/admin/posts` | 管理员 | 全部记录 / 新建记录 |
| PUT / DELETE | `/api/admin/posts/{id}` | 管理员 | 更新 / 删除记录 |
| GET | `/api/resume` | 公开 | 按 `experience / education / project / skill` 分组的简历 |
| GET / POST | `/api/admin/resume-items` | 管理员 | 全部简历条目 / 新建 |
| PUT / DELETE | `/api/admin/resume-items/{id}` | 管理员 | 更新 / 删除 |
| GET | `/api/hobbies` | 公开 | 兴趣列表 |
| GET | `/api/admin/hobbies` | 管理员 | 全部兴趣 |
| PUT / DELETE | `/api/admin/hobbies/{id}` | 管理员 | 更新 / 删除 |
| GET | `/api/notes` | 公开 | 已公开的学习笔记列表（不含正文，减小体积） |
| GET | `/api/notes/{id}` | 公开 | 已公开的笔记详情（含 Markdown 正文） |
| GET / POST | `/api/admin/notes` | 管理员 | 全部笔记 / 新建笔记 |
| PUT / DELETE | `/api/admin/notes/{id}` | 管理员 | 更新 / 删除笔记 |
| POST | `/api/admin/uploads` | 管理员 | 上传图片或 PDF 简历（multipart 字段名 `file`） |
| DELETE | `/api/admin/uploads/{filename}` | 管理员 | 删除已上传的文件 |

除登录与公开接口外，请求头需携带 `Authorization: Bearer <token>`。

## 部署到自己的服务器

目标环境：一台可访问的 Linux 服务器（安装 Docker 与 Docker Compose 插件）。
本文档以项目实际使用的域名 `https://shadows233.dpdns.org` 为例；换成自己的域名时，把域名替换掉即可。

```bash
# 1. 拉取代码
git clone https://github.com/chenran2022/personal_page.git
cd personal_page

# 2. 配置生产环境变量
cp .env.example .env
# 修改为强密码：
#   POSTGRES_PASSWORD=...       数据库密码（建议只使用字母数字）
#   ADMIN_USERNAME / ADMIN_PASSWORD   后台登录账号密码
#   JWT_SECRET=...              执行 openssl rand -hex 32 生成
#   WEB_PORT=8080              前端容器映射到宿主机的端口（默认仅绑定 127.0.0.1，由 Caddy 反代）
#   WEB_BIND=127.0.0.1         默认只允许本机访问；若不用反代、直接对外提供 HTTP，设为 0.0.0.0 且 WEB_PORT=80
#   注意：生产编排会根据 POSTGRES_* 自行拼接 DATABASE_URL，无需手动维护
#   其余可选项（JWT_EXPIRE_HOURS、MAX_UPLOAD_MB）见 .env.example 注释

# 3. 构建并启动（生产模式：Nginx 托管前端静态文件，并反向代理 /api 与 /uploads）
docker compose -f docker-compose.prod.yml up -d --build

# 4. 检查
docker compose -f docker-compose.prod.yml ps
curl http://127.0.0.1:${WEB_PORT:-8080}/api/health
```

生产编排说明：

- 只有前端 Nginx 对外暴露端口，PostgreSQL 与 FastAPI 仅在容器网络内可见，`/api`、`/uploads` 由 Nginx 转发到后端。
- 前端使用 `Dockerfile.prod` 多阶段构建，支持前端路由回退（直接访问 `/diary/1`、`/admin` 不会 404）。
- 数据库数据保存在 Docker 卷 `postgres_data_prod`，上传图片保存在服务器的 `./uploads` 目录，升级或重建容器不会丢失内容。

### 使用域名上线并启用 HTTPS（shadows233.dpdns.org）

生产环境不需要在 `.env` 里配置域名：浏览器访问 `https://shadows233.dpdns.org` 时，页面、`/api`、`/uploads` 都走同一个 Nginx 入口，属于同源请求，前端代码里写的是相对路径 `/api/...`。

**第 1 步：把域名解析到服务器**

在域名服务商（如 dpdns.org 的管理面板）添加一条 DNS 记录：

| 记录类型 | 主机记录 | 记录值 |
|---|---|---|
| A | `shadows233`（即 `shadows233.dpdns.org`） | 你服务器的公网 IP |

服务器安全组 / 防火墙需要放行：`22`（SSH）、`80`（HTTP / 申请证书）、`443`（HTTPS）。
在任意电脑上执行 `nslookup shadows233.dpdns.org`，能看到你的服务器 IP 才算生效（一般几分钟到几十分钟）。

**第 2 步：启动生产容器（只监听本机 8080，由 Caddy 对外提供 HTTPS）**

```bash
# 在项目根目录的 .env 中设置
#   WEB_PORT=8080
# 然后启动
docker compose -f docker-compose.prod.yml up -d --build
curl http://127.0.0.1:8080/api/health   # 确认容器本身正常
```

**第 3 步：安装 Caddy 并反向代理**

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y caddy

# 用项目里的示例配置（已写好 shadows233.dpdns.org）
sudo cp deploy/Caddyfile.example /etc/caddy/Caddyfile
sudo systemctl reload caddy

# 检查
curl -I https://shadows233.dpdns.org
curl https://shadows233.dpdns.org/api/health
```

Caddy 会自动通过 Let's Encrypt 申请证书并在到期前续期。如果 `curl -I` 长时间超时或报证书错误，优先检查：DNS 是否已解析到本机公网 IP、安全组是否放行 80/443、云服务器是否封禁 80/443（部分国内云主机需备案后才能开放）。

也可以沿用服务器上已有的 Nginx + Certbot，把 80/443 反向代理到 `127.0.0.1:8080`，作用与 Caddy 相同。

> 换成自己的域名时：修改 `deploy/Caddyfile.example` 里的站点地址（或 `/etc/caddy/Caddyfile`），确保 DNS 已指向本服务器即可。

### 更新与备份

```bash
# 更新代码
git pull
docker compose -f docker-compose.prod.yml up -d --build

# 备份数据库
docker compose -f docker-compose.prod.yml exec -T db pg_dump -U personal personal_page > backup.sql

# 恢复数据库
cat backup.sql | docker compose -f docker-compose.prod.yml exec -T db psql -U personal -d personal_page

# 备份上传图片：直接打包 ./uploads 目录
tar -czf uploads-backup.tar.gz uploads/
```

## 导入本地笔记（可选）

如果本地已经有一批 Markdown 笔记（例如 `D:\文件\笔记`），可以用仓库自带的脚本整理成导入包，再传到服务器入库：

```bash
# 1. 本机（需要 Python 与 Pillow）：生成 notes.json + 压缩后的图片/附件
python scripts/import_notes/build_bundle.py --source "D:/文件/笔记" --out .local/notes_bundle

# 2. 传到服务器（图片进入 uploads/notes/，由后端 /uploads 静态托管）
scp -r .local/notes_bundle/uploads/notes server:~/personal_page/uploads/
scp .local/notes_bundle/notes.json server:~/notes.json

# 3. 服务器上导入数据库（按 source_path 幂等 upsert，可重复执行）
sudo docker cp ~/notes.json personal_page-backend-1:/tmp/notes.json
sudo docker exec -i personal_page-backend-1 python - /tmp/notes.json < backend/scripts/import_notes.py
```

- 要导入哪些文件、标题、分类、摘要、标签、是否公开，都在 `scripts/import_notes/build_bundle.py` 顶部的 `NOTES` 列表里维护。
- 脚本会把 Markdown 中的本地图片路径改写为 `/uploads/notes/...`，并把 png/jpg 压缩成 webp（最长边 1600px），GIF/SVG 原样保留。
- 再次调整笔记后，重新执行上面三步即可覆盖更新对应笔记（按 `source_path` 匹配）。

## GitHub 管理

- `.env`、`uploads/` 内的上传文件、`node_modules/` 等已在 `.gitignore` 中忽略，不会提交。
- 首次推送：`git push -u origin main`；之后日常提交 `git add . && git commit -m "..." && git push`。
- 本仓库 `origin` 指向 `https://github.com/chenran2022/personal_page.git`。

## 常见问题

- **后台登录提示用户名或密码错误**：检查 `.env` 的 `ADMIN_USERNAME` / `ADMIN_PASSWORD`，修改后执行 `docker compose up -d backend` 让容器重新读取环境变量。
- **后端启动报 `database_url / admin_username / admin_password / jwt_secret 未配置真实值`**：说明 `.env` 缺少对应项，或仍在使用 `change-me`、`replace-with-a-long-random-string` 等示例占位符。真实值只写在 `.env`，`config.py` 不设默认凭据。
- **`.env` 会不会被提交**：不会，`.gitignore` 已忽略 `.env`，仓库里只有 `.env.example` 模板。
- **页面刷新后 404**：生产环境请使用 `docker-compose.prod.yml`（Nginx 已配置路由回退），不要直接暴露 Vite dev server。
- **上传图片后前台看不到**：确认 `uploads/` 目录已挂载到后端容器，且图片地址以 `/uploads/` 开头。
- **修改数据库表结构**：当前版本在启动时自动创建缺失的表，尚未接入 Alembic 迁移；如后续需要修改已有表结构，请先备份数据库。
