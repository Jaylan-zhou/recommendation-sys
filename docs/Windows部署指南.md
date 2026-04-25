# Windows 部署指南

本文档指导你在 Windows 电脑上从零部署「基于RAG的个性化招聘岗位智能推荐系统」。

---

## 目录

1. [环境要求](#1-环境要求)
2. [安装基础工具](#2-安装基础工具)
3. [获取项目代码](#3-获取项目代码)
4. [启动数据库](#4-启动数据库)
5. [配置环境变量](#5-配置环境变量)
6. [安装后端依赖](#6-安装后端依赖)
7. [导入岗位数据](#7-导入岗位数据)
8. [启动前端](#8-启动前端)
9. [启动后端服务](#9-启动后端服务)
10. [验证部署](#10-验证部署)
11. [常见问题](#11-常见问题)

---

## 1. 环境要求

| 工具 | 最低版本 | 用途 |
| ---- | -------- | ---- |
| Python | 3.9 ~ 3.12（不支持 3.13+） | 运行后端 |
| Node.js | 18+ | 构建前端 |
| uv | 最新版 | Python 包管理器 |
| Docker Desktop | 最新版 | 运行 PostgreSQL + pgvector |
| Git | 最新版 | 克隆代码（可选） |

**硬件建议：** 内存 ≥ 8GB（模型加载约需 500MB），磁盘剩余 ≥ 5GB（PyTorch 约 2GB）。

---

## 2. 安装基础工具

### 2.1 Python

前往 [python.org](https://www.python.org/downloads/) 下载 Python 3.12 安装包。

安装时**务必勾选**「Add Python 3.12 to PATH」：

```
安装界面 → 勾选 "Add python.exe to PATH" → 点击 Install Now
```

安装完成后打开 **命令提示符**（`cmd`）或 **PowerShell** 验证：

```powershell
python --version
# 输出应为 Python 3.12.x
```

### 2.2 Node.js

前往 [nodejs.org](https://nodejs.org/) 下载 LTS 版本（如 20.x），双击安装即可。

验证：

```powershell
node --version
# 输出应为 v20.x.x

npm --version
# 输出应为 10.x.x
```

### 2.3 uv

在 PowerShell 中执行：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

安装完成后**重新打开**终端窗口，验证：

```powershell
uv --version
```

### 2.4 Docker Desktop

前往 [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/) 下载 Windows 版。

安装注意事项：

- 安装时会提示启用 **WSL 2**（Windows Subsystem for Linux），按提示同意即可
- 安装完成后需要**重启电脑**
- 重启后打开 Docker Desktop，等待左下角状态显示 **Engine running**

验证：

```powershell
docker --version
docker compose version
```

---

## 3. 获取项目代码

### 方式一：Git 克隆

```powershell
cd %USERPROFILE%\Desktop
git clone <你的仓库地址> RAG-recommendation
cd RAG-recommendation
```

### 方式二：直接拷贝

将项目文件夹复制到桌面，在终端中进入：

```powershell
cd %USERPROFILE%\Desktop\RAG-recommendation
```

---

## 4. 启动数据库

项目使用 Docker 运行 PostgreSQL + pgvector，数据库配置已写在 `docker-compose.yml` 中。

### 4.1 启动容器

在项目根目录执行：

```powershell
docker compose up -d
```

首次启动会自动拉取 `pgvector/pgvector:pg16` 镜像（约 500MB），并执行 `sql/init.sql` 创建表和索引。

### 4.2 确认数据库就绪

```powershell
docker compose ps
```

输出应显示 `rag-postgres` 状态为 `running` 且 `healthy`。

也可以直接连接数据库检查：

```powershell
docker exec -it rag-postgres psql -U rag -d rag_jobs -c "\dt"
```

应看到 `document` 和 `segment` 两张表。

> **注意：** 后续每次重启电脑后，Docker Desktop 会自动启动，但数据库容器需要手动启动：`docker compose up -d`，或在 Docker Desktop 中设置容器自动重启。

---

## 5. 配置环境变量

在项目根目录创建 `.env` 文件：

```powershell
notepad .env
```

写入以下内容：

```ini
DATABASE_URL=postgresql://rag:ragpassword@localhost:5432/rag_jobs
EMBEDDING_MODEL_NAME=BAAI/bge-small-zh-v1.5
SEED_COUNT=1000
TOP_K=10
```

> **国内网络额外配置：** 如果无法访问 HuggingFace，需要在后续命令中添加环境变量 `HF_ENDPOINT=https://hf-mirror.com`（见第 7 步和第 9 步）。

---

## 6. 安装后端依赖

在项目根目录执行：

```powershell
uv sync
```

此命令会：
- 创建 `.venv` 虚拟环境
- 安装所有 Python 依赖（包括 PyTorch，约 2GB，首次下载较慢）

下载速度慢时，可使用国内 PyTorch 镜像：

```powershell
set PYTORCH_MIRROR=https://mirrors.aliyun.com/pytorch-wheels/
uv sync
```

验证安装：

```powershell
uv run python -c "import fastapi; print(fastapi.__version__)"
```

---

## 7. 导入岗位数据

### 7.1 确认数据文件存在

项目已包含清洗好的数据文件 `data/cleaned_jobs.json`，跳过数据清洗步骤直接导入即可。

如果该文件不存在，需要先运行清洗脚本（需要有原始 CSV 文件）：

```powershell
uv run python scripts/clean_data.py
```

### 7.2 执行数据导入

```powershell
uv run python scripts/seed_data.py
```

**国内网络使用：**

```powershell
set HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/seed_data.py
```

脚本会：
1. 读取 `data/cleaned_jobs.json`
2. 取 1000 条记录（数据分析 500 + 运维 500）
3. 对每条记录构建摘要、分片文本
4. 下载嵌入模型（首次约 90MB）
5. 批量编码摘要和分片为 512 维向量
6. 写入 PostgreSQL

> 首次运行需要下载模型，耗时取决于网速。后续运行会复用已缓存的模型。
> 导入 1000 条记录预计耗时 3-5 分钟。

可通过 `SEED_COUNT` 调整导入数量：

```powershell
set SEED_COUNT=500
set HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/seed_data.py
```

导入成功后会输出：

```
验证：document=1000, segment=1962
```

---

## 8. 启动前端

### 8.1 安装前端依赖

```powershell
cd frontend
npm install
cd ..
```

> 如果 `npm install` 速度慢，可使用淘宝镜像：
> ```powershell
> npm config set registry https://registry.npmmirror.com
> ```

### 8.2 构建前端（生产模式）

```powershell
cd frontend
npm run build
cd ..
```

构建产物输出到 `frontend/dist/` 目录，后端会自动托管这些静态文件。

> **开发模式（可选）：** 如果需要前后端分离开发调试，用 `npm run dev` 代替 `npm run build`，另开一个终端运行。前端开发服务器监听 `http://localhost:5173`，API 请求自动代理到后端 `localhost:8000`。

---

## 9. 启动后端服务

在项目根目录执行：

```powershell
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**国内网络使用：**

```powershell
set HF_ENDPOINT=https://hf-mirror.com
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

首次启动后，第一次调用推荐接口时会触发模型加载（约 10-30 秒），之后请求会正常响应。

启动成功后终端输出：

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

---

## 10. 验证部署

### 10.1 浏览器访问

| 地址 | 说明 |
| ---- | ---- |
| http://localhost:8000 | 前端页面 |
| http://localhost:8000/docs | Swagger API 文档 |
| http://localhost:8000/api/health | 健康检查 |

### 10.2 健康检查

浏览器打开 `http://localhost:8000/api/health`，应返回：

```json
{
  "status": "ok",
  "document_count": 1000,
  "segment_count": 1962,
  "model_loaded": true
}
```

- `document_count` 和 `segment_count` 应大于 0
- `model_loaded` 可能在首次启动时为 `false`，调用一次推荐接口后变为 `true`

### 10.3 测试推荐功能

**方式一：浏览器**

访问 http://localhost:8000 ，上传 `data/sample_resumes/` 目录下的测试简历文件（`.txt` 或 `.pdf`）。

**方式二：curl 命令**

```powershell
curl -X POST http://localhost:8000/api/recommend -F "resume=@data/sample_resumes/resume_data_analyst.txt"
```

应返回包含 `matches` 数组的 JSON，每条结果包含岗位名称、匹配分片、相似度分数。

---

## 11. 常见问题

### Q1: `docker compose up -d` 报错 "Cannot connect to the Docker daemon"

Docker Desktop 没有启动。打开 Docker Desktop 应用，等待状态变为 **Engine running** 后重试。

### Q2: `uv` 命令找不到

安装 uv 后需要重新打开终端窗口。如果仍然找不到，确认 `%USERPROFILE%\.local\bin` 已加入系统 PATH。

### Q3: `uv sync` 下载 PyTorch 太慢

使用国内镜像加速：

```powershell
set PYTORCH_MIRROR=https://mirrors.aliyun.com/pytorch-wheels/
uv sync
```

### Q4: `seed_data.py` 报错模型下载失败

设置 HuggingFace 镜像后重试：

```powershell
set HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/seed_data.py
```

### Q5: 启动后端报错 "connection refused" 或数据库连接失败

1. 确认 Docker 容器正在运行：`docker compose ps`
2. 确认 `.env` 文件中的 `DATABASE_URL` 与 `docker-compose.yml` 一致，用户名 `rag`，密码 `ragpassword`
3. 检查端口 5432 是否被其他 PostgreSQL 实例占用：`netstat -ano | findstr 5432`

### Q6: 第一次推荐请求很慢（10-30 秒）

首次请求需要加载嵌入模型到内存，后续请求会正常。属于正常现象。

### Q7: `npm install` 报错或很慢

切换到国内 npm 镜像：

```powershell
npm config set registry https://registry.npmmirror.com
cd frontend
npm install
```

### Q8: PowerShell 中 `set` 设置的环境变量不生效

`set` 是 cmd 命令。在 PowerShell 中应使用：

```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"
uv run python scripts/seed_data.py
```

### Q9: 如何重新导入数据（重置数据库）

```powershell
set HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/seed_data.py
```

`seed_data.py` 每次运行会先 `TRUNCATE` 清空旧数据再重新导入，可以安全重复执行。

### Q10: 如何停止所有服务

```powershell
# 停止后端：在运行 uvicorn 的终端按 Ctrl+C

# 停止数据库
docker compose down
```

如需保留数据库数据，使用 `docker compose stop`（仅停止容器，不删除数据）。`docker compose down` 会删除容器但保留数据卷（`pgdata`），数据不会丢失。

---

## 快速命令速查表

```powershell
# 1. 启动数据库
docker compose up -d

# 2. 导入数据（国内网络）
set HF_ENDPOINT=https://hf-mirror.com
uv run python scripts/seed_data.py

# 3. 构建前端
cd frontend && npm run build && cd ..

# 4. 启动后端（国内网络）
set HF_ENDPOINT=https://hf-mirror.com
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000

# 5. 访问
# http://localhost:8000
```
