
from app.database.vector_store import vector_store
from app.retrieval.bm25_search import BM25SearchService
from app.retrieval.hybrid_search import HybridSearchService


# =====================================
# 1. 准备模拟简历数据
# =====================================

resumes = [
    {
        "employee_id": "HYBRID_TEST_001",
        "employee_name": "测试员工张三",
        "source_file": "test_zhangsan.pdf",
        "text": (
            "张三，熟悉 Python、FastAPI、MySQL。"
            "具有三年后端开发经验，参与过企业级 API 服务建设。"
        )
    },
    {
        "employee_id": "HYBRID_TEST_002",
        "employee_name": "测试员工李四",
        "source_file": "test_lisi.pdf",
        "text": (
            "李四，熟悉 Java、Spring Boot、MySQL。"
            "具有四年 Java 后端开发经验。"
        )
    },
    {
        "employee_id": "HYBRID_TEST_003",
        "employee_name": "测试员工王五",
        "source_file": "test_wangwu.pdf",
        "text": (
            "王五，熟悉 Python、Django、Redis。"
            "具有两年 Web 开发经验。"
        )
    }
]


# =====================================
# 2. 创建 BM25 服务
# =====================================

bm25_service = BM25SearchService()

all_documents = []
all_metadatas = []


try:
    # =================================
    # 3. 将相同简历写入 ChromaDB 和 BM25
    # =================================

    for resume in resumes:

        employee_id = resume["employee_id"]

        # 清理可能遗留的测试数据
        vector_store.delete_resume(employee_id)

        # 写入 ChromaDB
        chunk_count = vector_store.add_resume(
            employee_id=employee_id,
            employee_name=resume["employee_name"],
            source_file=resume["source_file"],
            text=resume["text"]
        )

        print(
            f"{employee_id} 写入 ChromaDB："
            f"{chunk_count} 个 Chunk"
        )

        # 使用相同的 Chunk 切分规则
        chunks = vector_store.chunker.split_text(
            resume["text"]
        )

        # 为 BM25 建立与 ChromaDB 一致的 ID
        for index, chunk in enumerate(chunks):

            chunk_id = f"{employee_id}_chunk_{index}"

            all_documents.append(chunk)

            all_metadatas.append({
                "id": chunk_id,
                "employee_id": employee_id,
                "employee_name": resume["employee_name"],
                "source_file": resume["source_file"],
                "chunk_index": index,
                "document_type": "resume"
            })

    # =================================
    # 4. 构建 BM25 索引
    # =================================

    bm25_count = bm25_service.build_index(
        documents=all_documents,
        metadatas=all_metadatas
    )

    print("\nBM25 索引构建成功：", bm25_count)

    # =================================
    # 5. 创建真实混合检索服务
    # =================================

    hybrid_service = HybridSearchService(
        vector_service=vector_store,
        bm25_service=bm25_service
    )

    # =================================
    # 6. 执行真实混合检索
    # =================================

    query = "寻找熟悉 Python 和 FastAPI 的后端开发人才"

    results = hybrid_service.search(
        query=query,
        top_k=5,
        vector_top_k=5,
        bm25_top_k=5
    )

    print("\n真实混合检索结果：")
    print("查询问题：", query)

    for rank, result in enumerate(results, start=1):

        print("-" * 50)
        print("排名：", rank)
        print("Chunk ID：", result["id"])
        print("员工ID：", result["metadata"].get("employee_id"))
        print("员工姓名：", result["metadata"].get("employee_name"))
        print("向量排名：", result["vector_rank"])
        print("BM25排名：", result["bm25_rank"])
        print("RRF分数：", round(result["rrf_score"], 6))
        print("简历内容：", result["document"])

    # =================================
    # 7. 验证结果
    # =================================

    result_ids = [
        result["id"]
        for result in results
    ]

    assert len(result_ids) == len(set(result_ids)), (
        "混合检索结果存在重复 Chunk ID"
    )

    assert results, "没有检索到任何结果"

    assert all(
        result["metadata"].get("employee_id")
        for result in results
    ), "检索结果缺少员工 ID"

    print("\n真实混合检索测试通过！")

finally:

    # =================================
    # 8. 清理 ChromaDB 测试数据
    # =================================

    for resume in resumes:
        vector_store.delete_resume(
            resume["employee_id"]
        )

    print("\n测试员工的 ChromaDB 数据已清理。")
