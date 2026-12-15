
# 使用 Python 3.12 轻量级镜像
FROM python:3.12-slim

# 设置 Python 运行环境
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# 设置容器工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 升级 pip
RUN python -m pip install --upgrade pip

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install -r requirements.txt

# 复制项目代码
COPY . .

# 创建数据和日志目录
RUN mkdir -p /app/storage/chroma /app/logs

# 设置 ChromaDB 数据目录和模型缓存目录
ENV CHROMA_PERSIST_DIR=/app/storage/chroma \
    HF_HOME=/app/storage/huggingface

# 启动飞书机器人
CMD ["python", "-m", "app.integrations.feishu_bot"]
