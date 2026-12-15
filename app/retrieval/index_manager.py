
class BM25IndexManager:
    """负责从 ChromaDB 加载数据并维护 BM25 索引。"""

    def __init__(self, vector_service, bm25_service):
        self.vector_service = vector_service
        self.bm25_service = bm25_service

    def rebuild_index(self):
        """从 ChromaDB 读取全部数据，重新构建 BM25 索引。"""

        # 1. 从 ChromaDB 获取全部简历 Chunk
        data = self.vector_service.collection.get(
            include=["documents", "metadatas"]
        )

        ids = data.get("ids") or []
        documents = data.get("documents") or []
        metadatas = data.get("metadatas") or []

        # 2. 检查数据是否为空
        if not documents:
            self.bm25_service.bm25 = None
            self.bm25_service.documents = []
            self.bm25_service.metadatas = []
            self.bm25_service.tokenized_corpus = []

            return 0

        # 3. 为每条 Metadata 补充 ChromaDB 的 Chunk ID
        indexed_metadatas = []

        for index, metadata in enumerate(metadatas):
            item = dict(metadata)
            item["id"] = ids[index]
            indexed_metadatas.append(item)

        # 4. 构建 BM25 索引
        count = self.bm25_service.build_index(
            documents=documents,
            metadatas=indexed_metadatas
        )

        return count

    def add_resume(
        self,
        employee_id,
        employee_name,
        source_file,
        text
    ):
        """写入简历，并同步重建 BM25 索引。"""

        count = self.vector_service.add_resume(
            employee_id=employee_id,
            employee_name=employee_name,
            source_file=source_file,
            text=text
        )

        self.rebuild_index()

        return count

    def delete_resume(self, employee_id):
        """删除简历，并同步重建 BM25 索引。"""

        self.vector_service.delete_resume(employee_id)

        self.rebuild_index()
