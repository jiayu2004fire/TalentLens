
from app.retrieval.bm25_search import BM25SearchService


# 1. 准备模拟简历 Chunk
documents = [
    "张三，熟悉 Python、FastAPI、MySQL，具备后端开发经验。",
    "李四，熟悉 Java、Spring Boot、MySQL，具备后端开发经验。",
    "王五，熟悉 Python、Django，具备 Web 开发经验。",
    "赵六，熟悉机器学习、深度学习和 PyTorch。",
    "钱七，具备 FastAPI 项目开发经验，熟悉 Python 服务端架构。"
]

# 2. 准备对应的人才元数据
metadatas = [
    {"id": "EMP001", "employee_name": "张三"},
    {"id": "EMP002", "employee_name": "李四"},
    {"id": "EMP003", "employee_name": "王五"},
    {"id": "EMP004", "employee_name": "赵六"},
    {"id": "EMP005", "employee_name": "钱七"}
]

# 3. 创建 BM25 服务
bm25_service = BM25SearchService()

# 4. 构建索引
count = bm25_service.build_index(
    documents,
    metadatas
)

print("索引构建成功，Chunk 数量：", count)

# 5. 执行关键词检索
results = bm25_service.search(
    query="FastAPI Python",
    top_k=3
)

print("\n检索结果：")

for result in results:
    print("-" * 40)
    print("员工ID：", result["id"])
    print("员工姓名：", result["metadata"]["employee_name"])
    print("匹配分数：", result["score"])
    print("简历内容：", result["document"])
