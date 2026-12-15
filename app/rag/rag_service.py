
from app.retrieval.search_service import talent_search_service
from app.services.llm_service import chat_completion

from app.rag.prompt_templates import (
    SYSTEM_PROMPT,
    build_rag_prompt
)


class RAGService:
    """TalentLens 检索增强生成服务。"""

    def __init__(self, search_service=None):
        # 注入统一人才检索服务
        self.search_service = (
            search_service or talent_search_service
        )

    def ask(self, question: str, top_k: int = 5):
        """
        根据人才知识库回答用户问题。

        question: 用户提出的问题
        top_k: 最终返回的候选资料数量
        """

        # 1. 检查用户问题
        if not question or not question.strip():
            raise ValueError("用户问题不能为空")

        if top_k <= 0:
            raise ValueError("top_k 必须大于 0")

        question = question.strip()

        # 2. 从人才知识库检索相关资料
        retrieved_chunks = self.search_service.search(
            query=question,
            top_k=top_k
        )

        # 3. 如果没有检索到资料，直接返回
        if not retrieved_chunks:
            return {
                "question": question,
                "answer": "暂未从人才知识库中检索到相关资料，无法提供可靠的人才推荐。",
                "retrieved_count": 0,
                "sources": []
            }

        # 4. 构建 RAG Prompt
        prompt = build_rag_prompt(
            question=question,
            retrieved_chunks=retrieved_chunks
        )

        # 5. 调用 DeepSeek 生成答案
        answer = chat_completion(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
            temperature=0.2,
            max_tokens=2000
        )

        # 6. 整理检索来源
        sources = []

        for item in retrieved_chunks:
            metadata = item.get("metadata") or {}

            sources.append({
                "employee_id": metadata.get("employee_id"),
                "employee_name": metadata.get("employee_name"),
                "source_file": metadata.get("source_file"),
                "document": item.get("document", ""),
                "rerank_score": item.get("rerank_score")
            })

        # 7. 返回最终结果
        return {
            "question": question,
            "answer": answer,
            "retrieved_count": len(retrieved_chunks),
            "sources": sources
        }


# 创建 RAG 服务实例
rag_service = RAGService()
