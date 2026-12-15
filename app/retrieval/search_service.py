
from app.database.vector_store import vector_store
from app.retrieval.bm25_search import BM25SearchService
from app.retrieval.hybrid_search import HybridSearchService
from app.retrieval.index_manager import BM25IndexManager
from app.retrieval.reranker import RerankerService


class TalentSearchService:
    """统一人才检索服务。"""

    def __init__(self):
        # 1. 初始化 BM25 服务
        self.bm25_service = BM25SearchService()

        # 2. 初始化 BM25 索引管理器
        self.index_manager = BM25IndexManager(
            vector_service=vector_store,
            bm25_service=self.bm25_service
        )

        # 3. 启动时从 ChromaDB 重建 BM25 索引
        count = self.index_manager.rebuild_index()

        print(f"BM25 索引初始化完成，共加载 {count} 个 Chunk")

        # 4. 初始化混合检索服务
        self.hybrid_service = HybridSearchService(
            vector_service=vector_store,
            bm25_service=self.bm25_service
        )

        # 初始化 Reranker
        self.reranker = RerankerService()

    def search(self, query, top_k=5):
        """执行混合检索，并使用 Reranker 重排序。"""

        if not query or not query.strip():
            return []

        if not self.bm25_service.documents:
            return []

        # 第一步：混合检索，先召回更多候选人才
        candidates = self.hybrid_service.search(
            query=query,
            top_k=max(top_k * 3, 10)
        )

        if not candidates:
            return []

        # 第二步：Reranker 对候选简历重新排序
        results = self.reranker.rerank(
            query=query,
            candidates=candidates,
            top_k=top_k 
        )

        return results

    def add_resume(
        self,
        employee_id,
        employee_name,
        source_file,
        text
    ):
        """新增简历并同步 BM25 索引。"""

        return self.index_manager.add_resume(
            employee_id=employee_id,
            employee_name=employee_name,
            source_file=source_file,
            text=text
        )

    def delete_resume(self, employee_id):
        """删除简历并同步 BM25 索引。"""

        self.index_manager.delete_resume(employee_id)


# 创建统一服务实例
talent_search_service = TalentSearchService()
