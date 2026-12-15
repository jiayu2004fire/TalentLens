
from app.retrieval.hybrid_search import HybridSearchService


# 模拟向量检索服务
class MockVectorService:

    def search(self, query, top_k=10):
        return [
            {
                "id": "EMP001_chunk_0",
                "document": "张三，熟悉 Python 和 FastAPI",
                "metadata": {"employee_id": "EMP001"},
                "distance": 0.15
            },
            {
                "id": "EMP002_chunk_0",
                "document": "李四，熟悉 Java 和 Spring Boot",
                "metadata": {"employee_id": "EMP002"},
                "distance": 0.25
            },
            {
                "id": "EMP003_chunk_0",
                "document": "王五，熟悉 Python 和 Django",
                "metadata": {"employee_id": "EMP003"},
                "distance": 0.35
            }
        ][:top_k]


# 模拟 BM25 检索服务
class MockBM25Service:

    def search(self, query, top_k=10):
        return [
            {
                "id": "EMP001",
                "document": "张三，熟悉 Python 和 FastAPI",
                "metadata": {
                    "employee_id": "EMP001",
                    "employee_name": "张三"
                },
                "score": 0.8
            },
            {
                "id": "EMP004",
                "document": "赵六，熟悉 FastAPI 和 MySQL",
                "metadata": {
                    "employee_id": "EMP004",
                    "employee_name": "赵六"
                },
                "score": 0.7
            },
            {
                "id": "EMP002",
                "document": "李四，熟悉 Java 和 Spring Boot",
                "metadata": {
                    "employee_id": "EMP002",
                    "employee_name": "李四"
                },
                "score": 0.6
            }
        ][:top_k]


# 1. 创建混合检索服务
hybrid_service = HybridSearchService(
    vector_service=MockVectorService(),
    bm25_service=MockBM25Service()
)

# 2. 执行混合检索
results = hybrid_service.search(
    query="Python FastAPI",
    top_k=5
)

# 3. 输出结果
print("\n混合检索结果：")

for rank, result in enumerate(results, start=1):
    print("-" * 45)
    print("排名：", rank)
    print("员工ID：", result["metadata"].get("employee_id"))
    print("员工姓名：", result["metadata"].get("employee_name"))
    print("RRF分数：", round(result["rrf_score"], 6))
    print("向量检索排名：", result["vector_rank"])
    print("BM25检索排名：", result["bm25_rank"])
    print("简历内容：", result["document"])

# 4. 检查去重
assert len(results) == 4, "结果去重失败"

# 5. 检查排序
assert results[0]["rrf_score"] >= results[1]["rrf_score"]

# 6. 检查张三是否融合了两种检索排名
zhang_san = next(
    item for item in results
    if item["metadata"].get("employee_id") == "EMP001"
)

assert zhang_san["vector_rank"] == 1
assert zhang_san["bm25_rank"] == 1

print("\n混合检索测试全部通过！")
