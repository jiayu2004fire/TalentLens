
from app.retrieval.search_service import talent_search_service


test_resumes = [
    {
        "employee_id": "SEARCH_TEST_001",
        "employee_name": "检索测试张三",
        "source_file": "search_test_001.pdf",
        "text": "张三，熟悉 Python、FastAPI、MySQL，具有三年后端开发经验。"
    },
    {
        "employee_id": "SEARCH_TEST_002",
        "employee_name": "检索测试李四",
        "source_file": "search_test_002.pdf",
        "text": "李四，熟悉 Java、Spring Boot，具有四年后端开发经验。"
    }
]

try:
    # 1. 新增测试简历
    for resume in test_resumes:
        count = talent_search_service.add_resume(**resume)
        print(
            f"新增 {resume['employee_name']}，"
            f"Chunk 数量：{count}"
        )

    # 2. 执行统一混合检索
    results = talent_search_service.search(
        query="寻找熟悉 Python 和 FastAPI 的人才",
        top_k=5
    )

    print("\n统一人才检索结果：")

    for index, result in enumerate(results, start=1):
        print("-" * 40)
        print("排名：", index)
        print("员工：", result["metadata"].get("employee_name"))
        print("员工ID：", result["metadata"].get("employee_id"))
        print("RRF分数：", round(result["rrf_score"], 6))

    # 3. 验证检索结果
    assert results, "检索结果为空"

    assert any(
        result["metadata"].get("employee_id") == "SEARCH_TEST_001"
        for result in results
    ), "没有检索到目标测试员工"

    print("\n统一人才检索服务测试通过！")

finally:
    # 4. 清理测试数据
    for resume in test_resumes:
        talent_search_service.delete_resume(
            resume["employee_id"]
        )

    print("测试数据清理完成！")
