
from app.rag.rag_service import rag_service


# 准备三条临时测试人才资料
test_resumes = [
    {
        "employee_id": "RAG_TEST_001",
        "employee_name": "张三",
        "source_file": "RAG_TEST_张三.pdf",
        "text": """
        张三，拥有三年后端开发经验。
        熟悉 Python、FastAPI、MySQL。
        曾参与企业内部 AI Agent 系统开发，
        使用 LangChain 构建智能问答应用。
        """
    },
    {
        "employee_id": "RAG_TEST_002",
        "employee_name": "李四",
        "source_file": "RAG_TEST_李四.pdf",
        "text": """
        李四，拥有四年后端开发经验。
        熟悉 Java、Spring Boot、MySQL。
        曾负责企业级业务系统开发。
        """
    },
    {
        "employee_id": "RAG_TEST_003",
        "employee_name": "王五",
        "source_file": "RAG_TEST_王五.pdf",
        "text": """
        王五，拥有两年 Web 开发经验。
        熟悉 Python、Django、Redis。
        曾参与企业网站开发。
        """
    }
]


def test_rag():
    added_ids = []

    try:
        print("=" * 50)
        print("开始 RAG 端到端测试")
        print("=" * 50)

        # 第一步：将临时人才资料写入知识库
        print("\n【第一步】写入测试人才资料")

        for resume in test_resumes:
            rag_service.search_service.add_resume(**resume)
            added_ids.append(resume["employee_id"])
            print(f"已添加：{resume['employee_name']}")

        # 第二步：提出人才查询问题
        question = "请推荐熟悉 Python、FastAPI，并有 AI Agent 开发经验的人才。"

        print("\n【第二步】执行 RAG 查询")
        print("用户问题：", question)

        result = rag_service.ask(
            question=question,
            top_k=3
        )

        
        # 第三步：输出检索结果
        print("\n【第三步】检索结果")

        print("返回字段：", list(result.keys()))

        print("实际检索数量：", result["retrieved_count"])

        for index, item in enumerate(
            result["sources"], start=1
        ):
            print(f"\n候选人 {index}")
            print("姓名：", item.get("employee_name"))
            print("员工ID：", item.get("employee_id"))
            print("简历文件：", item.get("source_file"))
            print("重排序分数：", item.get("rerank_score"))


        # 第四步：输出大模型回答
        print("\n【第四步】DeepSeek 生成回答")
        print(result["answer"])
        
    except Exception as e:
        print("\nRAG 测试发生错误：")
        print(type(e).__name__, str(e))

    finally:
        # 无论测试成功还是失败，都清理临时数据
        print("\n【清理】删除临时测试人才资料")

        for employee_id in added_ids:
            try:
                rag_service.search_service.delete_resume(employee_id)
                print(f"已删除：{employee_id}")
            except Exception as e:
                print(f"删除失败：{employee_id}，原因：{e}")

        print("\n测试数据清理结束。")


if __name__ == "__main__":
    test_rag()
