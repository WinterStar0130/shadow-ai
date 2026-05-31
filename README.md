# Shadow AI

中文论文AI率优化平台。

> 注意：后端依赖 FastAPI，建议使用 Python 3.10 或更高版本。

## 项目结构

- `pages/` - Next.js 前端页面
- `styles/` - 全局 Tailwind 样式
- `backend/` - FastAPI 后端
- `requirements.txt` - 后端 Python 依赖
- `package.json` - 前端依赖和启动命令

## 功能概览

- 首页产品介绍
- 邮箱/手机号登录，微信登录预留接口
- 用户后台：论文上传、检测报告上传、剩余字数、历史记录
- AI自动改写接口，保持原意并输出优化结果
- SQLite 数据库：用户、上传记录、使用记录

## 运行步骤

### 前端

1. 进入项目目录：

```bash
cd f:\Shadow-Ai
```

2. 安装依赖：

```bash
npm install
```

3. 启动前端：

```bash
npm run dev
```

前端默认运行在 `http://localhost:3000`。

### 后端

1. 使用 Python 3.10+ 创建虚拟环境（推荐）：

```bash
python -m venv .venv
.\.venv\Scripts\activate
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 启动后端：

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

后端默认运行在 `http://localhost:8000`。

## 使用说明

1. 打开 `http://localhost:3000`。
2. 点击“开始降AI率”，进入登录页。
3. 使用邮箱或手机号登录，进入用户后台。
4. 在后台中粘贴论文、检测报告，或上传内容。
5. 点击“开始优化”，查看系统分析与改写结果。

## 备注

- 当前 AI 改写为 MVP 模拟版本，采用简单的中文替换策略模拟人类化改写。
- 微信登录已预留接口，后续可接入真实 OAuth/扫码登录流程。
