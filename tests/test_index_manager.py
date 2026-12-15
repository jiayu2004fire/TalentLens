
from app.database.vector_store import vector_store
from app.retrieval.bm25_search import BM25SearchService
from app.retrieval.index_manager import BM25IndexManager


# 1. 创建 BM25 服务
bm25_service = BM25SearchService()

# 2. 创建索引管理器
index_manager = BM25IndexManager(
    vector_service=vector_store,
    bm25_service=bm25_service
)

# 3. 准备测试简历
test_resumes = [
    {
        "employee_id": "INDEX_TEST_001",
        "employee_name": "索引测试张三",
        "source_file": "index_test_001.pdf",
        "text": "张三，熟悉 Python、FastAPI，具有三年后端开发经验。"
    },
    {
        "employee_id": "INDEX_TEST_002",
        "employee_name": "索引测试李四",
        "source_file": "index_test_002.pdf",
        "text": "李四，熟悉 Java、Spring Boot，具有四年后端开发经验。"
    }
]

try:
    # 4. 新增简历并自动同步索引
    for resume in test_resumes:
        count = index_manager.add_resume(**resume)

        print(
            f"新增员工：{resume['employee_id']}，"
            f"写入 Chunk：{count}"
        )

        print(
            "当前 BM25 索引数量：",
            len(bm25_service.documents)
        )

    # 5. 验证索引数量
    assert len(bm25_service.documents) == 2

    # 6. 测试 BM25 检索
    results = bm25_service.search(
        query="Python FastAPI",
        top_k=5
    )

    print("\nBM25 检索结果：")

    for result in results:
        print(
            result["id"],
            result["metadata"].get("employee_name")
        )

    assert results

    # 7. 删除第一份简历
    index_manager.delete_resume("INDEX_TEST_001")

    print(
        "\n删除第一份简历后，BM25 索引数量：",
        len(bm25_service.documents)
    )

    assert len(bm25_service.documents) == 1

    assert all(
        metadata.get("employee_id") != "INDEX_TEST_001"
        for metadata in bm25_service.metadatas
    )

    # 8. 删除第二份简历
    index_manager.delete_resume("INDEX_TEST_002")

    print(
        "删除第二份简历后，BM25 索引数量：",
        len(bm25_service.documents)
    )

    assert len(bm25_service.documents) == 0
    assert bm25_service.bm25 is None

    print("\nBM25 索引自动同步测试全部通过！")

finally:
    # 9. 兜底清理测试数据
    for resume in test_resumes:
        vector_store.delete_resume(
            resume["employee_id"]
        )

    index_manager.rebuild_index()

    print("测试数据清理完成！")
