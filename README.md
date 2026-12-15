# TalentLens · 人才智能检索系统

TalentLens 是一个基于 **FastAPI + LangGraph + 混合检索（Chroma 向量 + BM25）+ 飞书机器人** 的企业级人才与制度智能问答系统。它可以解析简历与公司制度文档，完成结构化抽取、向量化入库，并通过 RAG 回答人才检索、制度咨询、天气查询等问题。

## 核心能力

- **简历解析与结构化抽取**：支持 PDF / DOCX / TXT / Markdown 简历解析，结合大模型抽取姓名、联系方式、教育背景、技能、工作与项目经历等字段，并以 Pydantic 校验结果；通过简历文本哈希做去重。
- **公司制度问答**：制度文档经清洗、分块、向量化后入库，回答员工关于考勤、请假、报销、出差、福利等问题，严格基于制度原文，不做编造。
- **混合检索 + 重排**：Chroma 向量召回与 BM25 关键词召回融合，再由 Reranker 精排，提升检索准确度。
- **Agent 工作流编排**：基于 LangGraph 的意图路由，自动区分「人才检索 / 制度问答 / 天气查询」等请求并分发到对应服务。
- **飞书机器人接入**：通过飞书长连接接收消息事件，完成身份识别、消息去重与回复。
- **工程化交付**：提供 Dockerfile 与 docker-compose 一键部署方案，并附带覆盖检索、RAG、抽取、清洗等模块的 pytest 测试。

## 技术栈

| 方向 | 选型 |
| --- | --- |
| Web 服务 | FastAPI、Uvicorn |
| Agent 编排 | LangGraph、LangChain |
| 向量库 | ChromaDB |
| 关键词检索 | jieba、rank-bm25 |
| Embedding / 重排 | sentence-transformers（默认 `BAAI/bge-small-zh-v1.5`） |
| 关系数据库 | MySQL、SQLAlchemy、PyMySQL |
| 文档解析 | pdfplumber、python-docx |
| 大模型 | DeepSeek（OpenAI 兼容接口） |
| 飞书接入 | lark-oapi |
| 数据校验 | Pydantic |
| 部署 | Docker、docker-compose |

## 目录结构

```
TalentLens/
├── main.py                     # FastAPI 入口
├── app/
│   ├── api/                    # 接口层：health / chat(SSE 流式) / database
│   ├── core/                   # 配置加载
│   ├── database/               # MySQL 会话、ORM 模型、Chroma 向量库封装
│   ├── ingestion/              # 文档加载、清洗、LLM 清洗、分块、Embedding
│   ├── retrieval/              # BM25、混合检索、索引管理、重排、统一检索服务
│   ├── rag/                    # 人才 RAG、制度 RAG 与提示词模板
│   ├── workflows/              # LangGraph 多意图工作流
│   ├── integrations/           # 飞书机器人 / 飞书客户端 / 天气客户端
│   ├── services/               # 业务服务：简历抽取、候选人、消息处理、LLM 等
│   └── schemas/                # Pydantic 数据结构
├── database/                   # init.sql 与飞书事件仓储
├── scripts/                    # 调试与验证脚本
├── tests/                      # pytest 测试集
├── data/raw/                   # 原始简历与制度文档（不入库）
├── storage/                    # Chroma 持久化与模型缓存（不入库）
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## 快速开始

### 1. 环境要求

- Python 3.12
- MySQL 8.x（可选，用于候选人结构化数据落库）
- 可访问 Hugging Face 以首次下载 Embedding 模型

### 2. 安装依赖

```bash
git clone https://github.com/jiayu2004fire/TalentLens.git
cd TalentLens
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

在 `.env` 中填写 `DEEPSEEK_API_KEY`、MySQL 连接信息以及飞书应用的 `FEISHU_APP_ID` / `FEISHU_APP_SECRET`。`.env` 已被 Git 忽略，不会进入版本库。

### 4. 初始化数据库

```bash
mysql -u root -p < database/init.sql
```

确保 `.env` 中的 `MYSQL_DATABASE` 与初始化脚本中的库名一致。

### 5. 启动服务

启动 FastAPI 接口服务：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

启动飞书机器人（长连接模式，无需公网回调地址）：

```bash
python -m app.integrations.feishu_bot
```

### 6. Docker 一键部署

```bash
docker compose up -d --build
```

容器默认以 `python -m app.integrations.feishu_bot` 启动，`storage/` 与 `logs/` 通过卷挂载持久化。

## 主要接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 服务欢迎信息 |
| GET | `/api/health` | 健康检查 |
| GET | `/api/database/test` | MySQL 连接连通性检查 |
| POST | `/api/chat/stream` | 流式对话（SSE），支持自定义 `system_prompt` |

## 测试

```bash
pytest tests/ -v
```

部分测试（如 `test_llm_cleaner_api.py`、`test_validated_extract_api.py`）会真实调用外部模型接口，需要先在 `.env` 中配置有效的 API Key。

## 说明

- `data/raw/`、`storage/`、`logs/` 等运行时目录已被忽略；克隆后如需运行，请将简历与制度样例文档放入 `data/raw/resumes/` 与 `data/raw/policies/`。
- 首次运行会下载 Embedding 模型，耗时取决于网络环境。
- 本项目仅用于学习与内部实践，请勿将真实员工或候选人隐私数据提交至公开仓库。
