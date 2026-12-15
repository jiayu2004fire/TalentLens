
from sentence_transformers import CrossEncoder


class RerankerService:
    """使用 Cross-Encoder 对混合检索结果进行重排序。"""

    def __init__(
        self,
        model_name="BAAI/bge-reranker-base",
        max_length=512
    ):
        # 加载重排序模型
        self.model = CrossEncoder(
            model_name,
            max_length=max_length
        )

    def rerank(self, query, candidates, top_k=5):
        """根据用户问题，对候选简历重新排序。"""

        if not query or not query.strip():
            return []

        if not candidates or top_k <= 0:
            return []

        # 1. 构造问题与简历文本配对
        sentence_pairs = [
            (query, candidate.get("document", ""))
            for candidate in candidates
        ]

        # 2. 使用 CrossEncoder 计算匹配分数
        scores = self.model.predict(sentence_pairs)

        # 3. 将分数写入候选结果
        reranked_results = []

        for candidate, score in zip(candidates, scores):
            result = dict(candidate)

            result["rerank_score"] = float(score)

            reranked_results.append(result)

        # 4. 按重排序分数从高到低排列
        reranked_results.sort(
            key=lambda item: item["rerank_score"],
            reverse=True
        )

        # 5. 返回前 top_k 条
        return reranked_results[:top_k]
