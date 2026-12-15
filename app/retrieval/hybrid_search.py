
class HybridSearchService:
    """向量检索与 BM25 检索的融合服务。"""

    def __init__(
        self,
        vector_service,
        bm25_service,
        rrf_k=60
    ):
        self.vector_service = vector_service
        self.bm25_service = bm25_service
        self.rrf_k = rrf_k

    def _get_result_key(self, result):
        """优先使用统一的 Chunk ID 识别同一条简历片段。"""

        if result.get("id"):
            return str(result["id"])

        document = result.get("document")

        if document:
            return document.strip()

        return None

    def fuse_results(
        self,
        vector_results,
        bm25_results,
        top_k=5
    ):
        """使用 RRF 融合两种检索结果。"""

        if top_k <= 0:
            return []

        merged = {}

        # 第一部分：处理向量检索结果
        for rank, result in enumerate(
            vector_results,
            start=1
        ):

            key = self._get_result_key(result)

            if not key:
                continue

            if key not in merged:
                merged[key] = {
                    "id": result.get("id"),
                    "document": result.get("document"),
                    "metadata": result.get("metadata") or {},
                    "rrf_score": 0.0,
                    "vector_rank": None,
                    "bm25_rank": None
                }

            item = merged[key]

            item["rrf_score"] += (
                1 / (self.rrf_k + rank)
            )

            item["vector_rank"] = rank

        # 第二部分：处理 BM25 检索结果
        for rank, result in enumerate(
            bm25_results,
            start=1
        ):

            key = self._get_result_key(result)

            if not key:
                continue

            if key not in merged:
                merged[key] = {
                    "id": result.get("id"),
                    "document": result.get("document"),
                    "metadata": result.get("metadata") or {},
                    "rrf_score": 0.0,
                    "vector_rank": None,
                    "bm25_rank": None
                }

            item = merged[key]

            item["rrf_score"] += (
                1 / (self.rrf_k + rank)
            )

            item["bm25_rank"] = rank

            # 补充向量检索中没有的元数据
            if not item["metadata"]:
                item["metadata"] = (
                    result.get("metadata") or {}
                )

        # 第三部分：按 RRF 分数从高到低排序
        ranked_results = sorted(
            merged.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        return ranked_results[:top_k]

    def search(
        self,
        query,
        top_k=5,
        vector_top_k=10,
        bm25_top_k=10
    ):
        """执行完整混合检索。"""

        if not query or not query.strip():
            return []

        if top_k <= 0:
            return []

        # 1. 向量检索
        vector_results = self.vector_service.search(
            query=query,
            top_k=vector_top_k
        )

        # 2. BM25 检索
        bm25_results = self.bm25_service.search(
            query=query,
            top_k=bm25_top_k
        )

        # 3. RRF 融合
        return self.fuse_results(
            vector_results=vector_results,
            bm25_results=bm25_results,
            top_k=top_k
        )
