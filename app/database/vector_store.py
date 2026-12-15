
from app.database.chroma import chroma_service
from app.ingestion.embedding import EmbeddingService
from app.ingestion.chunker import ResumeChunker


class VectorStoreService:
    """负责人才简历的向量写入和语义检索。"""

    def __init__(self):
        self.collection = chroma_service.talent_collection

        self.embedding_service = EmbeddingService()

        self.chunker = ResumeChunker(
            chunk_size=500,
            chunk_overlap=80
        )

    def add_resume(
        self,
        employee_id,
        employee_name,
        source_file,
        text
    ):
        """切分简历、生成向量并写入 ChromaDB。"""

        # 1. 切分简历文本
        chunks = self.chunker.split_text(text)

        if not chunks:
            return 0

        # 2. 生成文本向量
        embeddings = self.embedding_service.encode(chunks)

        # 3. 生成唯一 ID
        ids = [
            f"{employee_id}_chunk_{i}"
            for i in range(len(chunks))
        ]

        # 4. 生成 Metadata
        metadatas = [
            {
                "employee_id": str(employee_id),
                "employee_name": employee_name,
                "source_file": source_file,
                "chunk_index": i,
                "document_type": "resume"
            }
            for i in range(len(chunks))
        ]

        # 5. 删除该员工之前的向量记录
        self.collection.delete(
            where={"employee_id": str(employee_id)}
        )

        # 6. 写入 ChromaDB
        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return len(chunks)

    def search(
        self,
        query,
        top_k=3
    ):
        """根据用户问题进行语义检索。"""

        if not query or not query.strip():
            return []

        # 1. 将用户问题转换成向量
        query_embedding = self.embedding_service.encode(
            [query]
        )

        # 2. 在 ChromaDB 中检索
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )

        # 3. 整理检索结果
        records = []

        if not results["ids"] or not results["ids"][0]:
            return records

        for i in range(len(results["ids"][0])):
            records.append({
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })

        return records

    def delete_resume(self, employee_id):
        """删除指定员工的全部简历向量。"""

        self.collection.delete(
            where={"employee_id": str(employee_id)}
        )


# 创建统一的向量服务实例
vector_store = VectorStoreService()
