# 基于RAG的个性化招聘岗位智能推荐系统

本科毕业设计项目。用户上传简历（TXT/PDF），系统基于语义相似度推荐最匹配的岗位。

## 系统架构

```
用户浏览器 → FastAPI(localhost:8000) → PostgreSQL + pgvector(Docker)
                  ↓                              ↑
           BGE-small-zh-v1.5              HNSW 余弦相似度检索
           (中文嵌入模型, 本地)           (分段向量表)
```

核心流程：简历文本 → 向量化 → pgvector 余弦相似度检索 Top-K → 返回匹配岗位。

## 技术栈

| 组件 | 选型 | 说明 |
| ---- | ---- | ---- |
| 后端 | FastAPI | 异步 API 服务 |
| 数据库 | PostgreSQL 16 + pgvector | 关系存储 + 向量检索 |
| 嵌入模型 | BAAI/bge-small-zh-v1.5 | 512 维中文嵌入模型 |
| 分片 | RecursiveCharacterTextSplitter | 递归字符分割，中文分隔符优先 |
| 前端 | Vue 3 + Element Plus | 求职推荐网站 SPA |
| 容器 | OrbStack (Docker) | 仅运行数据库 |
| 包管理 | uv | Python 依赖管理 |

## 项目结构

```
├── app/                          # FastAPI 应用
│   ├── main.py                   # 入口：挂载路由 + 提供前端构建产物
│   ├── config.py                 # 配置常量（DB URL、模型名、分片参数）
│   ├── database.py               # DB 连接、插入、余弦相似度检索
│   ├── embedding.py              # 嵌入模型惰性加载 + 编码
│   ├── models.py                 # Pydantic 请求/响应模型
│   └── routers/
│       ├── recommend.py          # POST /api/recommend（支持 TXT/PDF）
│       └── health.py             # GET /api/health
├── frontend/                     # Vue 3 前端
│   ├── src/
│   │   ├── App.vue               # 根组件
│   │   ├── main.js               # Vue 引导
│   │   ├── api/recommend.js      # axios 请求封装
│   │   └── components/           # Vue 组件
│   ├── vite.config.js            # Vite 配置（/api 代理）
│   └── package.json
├── scripts/
│   ├── clean_data.py             # 原始CSV → 结构化JSON
│   └── seed_data.py              # JSON → 分片 → 向量化 → 写入PG
├── sql/
│   └── init.sql                  # 建表DDL（document + segment + HNSW索引）
├── data/
│   ├── cleaned_jobs.json         # 清洗后的岗位数据（44,475条）
│   └── sample_resumes/           # 测试简历
│       ├── resume_data_analyst.txt
│       └── resume_ops_engineer.txt
├── docs/
│   ├── 数据清洗过程记录.md        # 清洗过程文档（含MVP计划）
│   └── 后端系统设计文档.md        # 后端设计文档（含Mermaid图）
├── docker-compose.yml            # PostgreSQL + pgvector
├── pyproject.toml                # uv 项目配置 + 依赖
├── .env                          # 环境变量
└── .gitignore
```

## 快速开始

### 前置条件

- Python 3.9+
- Node.js 18+
- [uv](https://docs.astral.sh/uv/) 包管理器
- Docker 运行时（OrbStack / Docker Desktop）
- HuggingFace 镜像（国内网络需设置 `HF_ENDPOINT=https://hf-mirror.com`）

### 1. 安装依赖

```bash
uv sync
```

### 2. 启动数据库

```bash
docker compose up -d
```

首次启动会自动执行 `sql/init.sql` 创建表和 HNSW 索引。

如果已有 pgvector 容器在运行，手动创建数据库和表：

```bash
docker exec <容器名> psql -U postgres -c "CREATE DATABASE rag_jobs;"
docker exec <容器名> psql -U postgres -d rag_jobs -f /path/to/init.sql
```

然后修改 `.env` 中的 `DATABASE_URL` 指向已有容器。

### 3. 导入岗位数据

```bash
HF_ENDPOINT=https://hf-mirror.com uv run python scripts/seed_data.py
```

默认导入 1000 条（数据分析 500 + 运维 500），可通过 `SEED_COUNT` 环境变量调整：

```bash
SEED_COUNT=2000 HF_ENDPOINT=https://hf-mirror.com uv run python scripts/seed_data.py
```

### 4. 启动服务

**开发模式（前后端分离）：**

```bash
# 终端1：启动后端
HF_ENDPOINT=https://hf-mirror.com uv run uvicorn app.main:app --reload --port 8000

# 终端2：启动前端
cd frontend && npm run dev
```

浏览器访问 `http://localhost:5173`

**生产模式（单进程）：**

```bash
cd frontend && npm run build
HF_ENDPOINT=https://hf-mirror.com uv run uvicorn app.main:app --port 8000
```

浏览器访问 `http://localhost:8000`

### 5. 访问

- 前端页面：http://localhost:8000
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/api/health

### 6. 测试推荐

用测试简历验证：

```bash
# 数据分析方向
curl -X POST http://localhost:8000/api/recommend \
  -F "resume=@data/sample_resumes/resume_data_analyst.txt"

# 运维方向
curl -X POST http://localhost:8000/api/recommend \
  -F "resume=@data/sample_resumes/resume_ops_engineer.txt"
```

## API 接口

### POST /api/recommend

上传 TXT/PDF 简历，返回 Top-K 匹配岗位。

**请求**：`multipart/form-data`，字段 `resume` 为 .txt 或 .pdf 文件

**响应示例**：

```json
{
  "success": true,
  "query_preview": "个人简历 姓名：李明 求职意向：数据分析师...",
  "matches": [
    {
      "content": "岗位职责： 1、负责管理数据分析团队...",
      "chunk_position": 0,
      "job_name": "数据分析专家 - 饿了么",
      "job_summary": "数据分析专家 | 饿了么 | 武汉 | 1.8-2.5万/月 | 5-7年经验 | 本科 | 数据分析",
      "similarity": 0.8518
    }
  ]
}
```

### GET /api/health

返回系统状态。

```json
{
  "status": "ok",
  "document_count": 1000,
  "segment_count": 1962,
  "model_loaded": true
}
```

## 数据库设计

与开题报告一致的两表结构：

```sql
-- 文档表：每条岗位记录对应一行
document (id UUID, name VARCHAR, summary TEXT, summary_embedding VECTOR(512), file_type VARCHAR, created_at TIMESTAMP)

-- 分段表：JD 分片后的文本及向量
segment (id UUID, document_id UUID FK, content TEXT, embedding VECTOR(512), chunk_position INT, chunk_size INT, created_at TIMESTAMP)
```

- `summary_embedding`：文档摘要向量，用于两阶段检索的文档预过滤（MVP 暂未启用）
- `embedding`：分段向量，当前检索的直接对象
- HNSW 索引 + 余弦距离（`<=>` 运算符）
- `ON DELETE CASCADE`：删除文档时自动删除关联分段

## 配置项

通过 `.env` 或环境变量配置：

| 变量 | 默认值 | 说明 |
| ---- | ------ | ---- |
| DATABASE_URL | postgresql://postgres:postgres@localhost:5432/rag_jobs | PostgreSQL 连接串 |
| EMBEDDING_MODEL_NAME | BAAI/bge-small-zh-v1.5 | 嵌入模型名称 |
| SEED_COUNT | 1000 | 入库记录数（两个方向各取一半） |
| TOP_K | 10 | 推荐返回的岗位数量 |
| HF_ENDPOINT | - | HuggingFace 镜像地址（国内用 hf-mirror.com） |

## 数据来源

岗位数据来自阿里云天池开源数据集：[招聘数据集](https://tianchi.aliyun.com/dataset/163746)，包含数据分析和运维两个方向，经清洗后有效记录 44,475 条。
