
from app.database.policy_vector_store import PolicyVectorStoreService
from app.services.llm_service import chat_completion


# 当前测试得到的初始距离阈值
POLICY_DISTANCE_THRESHOLD = 1.0


# 制度问答专用的系统提示词
POLICY_SYSTEM_PROMPT = """
你是 TalentLens 公司的员工制度问答助手。

你的任务是根据提供的公司制度资料，回答员工提出的问题。

请严格遵守以下规则：
1. 回答必须以提供的制度资料为依据。
2. 不允许编造制度内容、时间、金额、比例或其他规定。
3. 如果资料中没有明确说明相关问题，请明确回答：
   "根据当前已收录的公司制度资料，暂时无法确认该问题。"
4. 如果不同制度资料涉及不同规定，应分别说明。
5. 回答应当清晰、简洁，使用员工容易理解的语言。
6. 不要把人才简历信息当作公司制度。
"""


class PolicyRAGService:
    """公司制度 RAG 问答服务。"""

    def __init__(self, search_service=None):
        # 使用独立的公司制度向量检索服务
        self.search_service = (
            search_service or PolicyVectorStoreService()
        )

    def ask(self, question: str, top_k: int = 3):
        """
        根据公司制度知识库回答员工问题。

        question：员工提出的问题
        top_k：最多检索多少条制度文本
        """

        # 1. 检查用户问题
        if not question or not question.strip():
            raise ValueError("用户问题不能为空")

        if not isinstance(top_k, int) or top_k <= 0:
            raise ValueError("top_k 必须是大于 0 的整数")

        question = question.strip()

        # 2. 从公司制度知识库检索相关内容
        retrieved_chunks = self.search_service.search(
            query=question,
            top_k=top_k
        )

        # 3. 如果没有检索到任何内容，直接返回
        if not retrieved_chunks:
            return {
                "question": question,
                "answer": "当前公司制度知识库中没有检索到相关资料，暂时无法提供可靠回答。",
                "retrieved_count": 0,
                "sources": []
            }

        # 4. 找出最相关的检索结果
        best_distance = min(
            item["distance"] for item in retrieved_chunks
        )

        # 5. 判断检索结果是否达到相关性要求
        if best_distance > POLICY_DISTANCE_THRESHOLD:
            return {
                "question": question,
                "answer": "根据当前已收录的公司制度资料，暂时无法确认该问题。",
                "retrieved_count": len(retrieved_chunks),
                "sources": [],
                "best_distance": best_distance
            }

        # 6. 整理检索到的制度内容
        context_parts = []
        sources = []

        for index, item in enumerate(retrieved_chunks, start=1):
            document = item.get("document", "")
            metadata = item.get("metadata") or {}

            source_file = metadata.get(
                "source_file",
                "未知制度文件"
            )

            context_parts.append(
                f"""
【制度资料 {index}】
来源文件：{source_file}
制度内容：
{document}
"""
            )

            # 收集来源文件名称，避免重复
            if source_file not in sources:
                sources.append(source_file)

        context = "\n".join(context_parts)

        # 7. 构建交给 DeepSeek 的 Prompt
        prompt = f"""
请根据下面检索到的公司制度资料，回答员工的问题。

【员工问题】
{question}

【检索到的制度资料】
{context}

请严格依据上述资料回答。
如果资料不足以支持明确结论，请说明无法确认，不要自行推测。
"""

        # 8. 调用已有的 DeepSeek 服务生成答案
        answer = chat_completion(
            prompt=prompt,
            system_prompt=POLICY_SYSTEM_PROMPT,
            temperature=0.2,
            max_tokens=2000
        )

        # 9. 返回答案和制度来源
        return {
            "question": question,
            "answer": answer,
            "retrieved_count": len(retrieved_chunks),
            "sources": sources,
            "best_distance": best_distance
        }


# 创建制度 RAG 服务实例
policy_rag_service = PolicyRAGService()
