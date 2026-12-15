
from app.retrieval.reranker import RerankerService


# 1. 初始化重排序服务
reranker = RerankerService()

# 2. 模拟用户招聘需求
query = "寻找熟悉 Python 和 FastAPI 的后端开发人才"

# 3. 模拟混合检索返回的候选简历
candidates = [
    {
        "id": "EMP001_chunk_0",
        "document": "张三，熟悉 Python、FastAPI、MySQL，具有三年后端开发经验。",
        "metadata": {
            "employee_id": "EMP001",
            "employee_name": "张三"
        },
        "rrf_score": 0.032
    },
    {
        "id": "EMP002_chunk_0",
        "document": "李四，熟悉 Java、Spring Boot，具有四年后端开发经验。",
        "metadata": {
            "employee_id": "EMP002",
            "employee_name": "李四"
        },
        "rrf_score": 0.030
    },
    {
        "id": "EMP003_chunk_0",
        "document": "王五，熟悉 Python、Django、Redis，具有两年 Web 开发经验。",
        "metadata": {
            "employee_id": "EMP003",
            "employee_name": "王五"
        },
        "rrf_score": 0.028
    }
]

# 4. 执行重排序
results = reranker.rerank(
    query=query,
    candidates=candidates,
    top_k=3
)

# 5. 输出结果
print("\nReranker 重排序结果：")

for rank, result in enumerate(results, start=1):
    print("-" * 50)
    print("排名：", rank)
    print("员工：", result["metadata"]["employee_name"])
    print("员工ID：", result["metadata"]["employee_id"])
    print("原始 RRF 分数：", result["rrf_score"])
    print("Reranker 分数：", round(result["rerank_score"], 6))
    print("简历内容：", result["document"])

# 6. 验证结果
assert len(results) == 3

assert all(
    "rerank_score" in result
    for result in results
)

scores = [
    result["rerank_score"]
    for result in results
]

assert scores == sorted(scores, reverse=True)

print("\nReranker 独立测试全部通过！")
