
from app.database.chroma import chroma_service
from app.ingestion.embedding import EmbeddingService
from app.ingestion.chunker import ResumeChunker


class PolicyVectorStoreService:
    """
    公司制度向量存储服务。

    负责：
    1. 制度文本分块
    2. 制度文本向量化
    3. 写入 ChromaDB 制度集合
    4. 根据问题检索制度内容
    """

    def __init__(self):
        # 使用公司制度集合，不使用人才简历集合
        self.collection = chroma_service.policy_collection

        # 复用已有的文本切分服务
        self.chunker = ResumeChunker(
            chunk_size=500,
            chunk_overlap=80
        )

        # 复用已有的 Embedding 模型
        self.embedding_service = EmbeddingService()

    def add_policy_documents(self, documents):
        """
        将制度文档分块、向量化并写入 ChromaDB。

        documents 的格式：
        [
            {
                "source_file": "请假管理制度.pdf",
                "content": "制度正文...",
                "document_type": "policy"
            }
        ]
        """

        total_chunks = 0

        for document in documents:

            source_file = document["source_file"]
            content = document["content"]

            # 1. 文本分块
            chunks = self.chunker.split_text(content)

            if not chunks:
                print(f"跳过空文档：{source_file}")
                continue

            # 2. 向量化
            embeddings = self.embedding_service.encode(chunks)

            # 3. 为每个文本块生成唯一 ID
            ids = [
                f"policy_{source_file}_{i}"
                for i in range(len(chunks))
            ]

            # 4. 保存每个文本块的来源信息
            metadatas = [
                {
                    "source_file": source_file,
                    "chunk_index": i,
                    "document_type": "policy"
                }
                for i in range(len(chunks))
            ]

            # 5. 删除该文件之前写入的旧数据
            # 避免重复执行时出现重复记录
            self.collection.delete(
                where={"source_file": source_file}
            )

            # 6. 写入制度向量集合
            self.collection.add(
                ids=ids,
                documents=chunks,
                embeddings=embeddings,
                metadatas=metadatas
            )

            total_chunks += len(chunks)

            print(
                f"写入成功：{source_file}，"
                f"文本块数量：{len(chunks)}"
            )

        return total_chunks

    def search(self, query, top_k=3):
        """
        根据问题检索相关制度文本。
        """

        # 将用户问题转换为向量
        query_embedding = self.embedding_service.encode(
            [query]
        )

        # 在制度集合中进行向量检索
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )

        # 整理检索结果
        records = []

        if results["documents"] and results["documents"][0]:

            for i, content in enumerate(results["documents"][0]):

                records.append({
                    "document": content,
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i]
                })

        return records


if __name__ == "__main__":

    from app.ingestion.policy_loader import load_policy_documents

    # 1. 加载制度文件
    policy_documents = load_policy_documents()

    # 2. 创建制度向量存储服务
    policy_store = PolicyVectorStoreService()

    # 3. 写入制度向量库
    total_chunks = policy_store.add_policy_documents(
        policy_documents
    )

    print("\n制度向量写入完成！")
    print(f"本次写入文本块总数：{total_chunks}")

    # 4. 测试语义检索
    test_query = "员工请假需要遵守什么规定？"

    search_results = policy_store.search(
        query=test_query,
        top_k=3
    )

    print("\n制度语义检索测试：")
    print(f"测试问题：{test_query}")

    for i, result in enumerate(search_results, start=1):

        print(f"\n检索结果 {i}")
        print("来源文件：", result["metadata"]["source_file"])
        print("文本块编号：", result["metadata"]["chunk_index"])
        print("相似度距离：", result["distance"])
        print("制度内容：", result["document"])
