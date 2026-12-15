
import jieba
from rank_bm25 import BM25Okapi


class BM25SearchService:
    """基于 BM25 算法的人才简历关键词检索服务。"""

    def __init__(self):
        self.bm25 = None
        self.documents = []
        self.metadatas = []
        self.tokenized_corpus = []

    def build_index(self, documents, metadatas):
        """
        根据简历文本 Chunk 构建 BM25 索引。

        documents: 简历文本列表
        metadatas: 每个 Chunk 对应的人才信息
        """

        if len(documents) != len(metadatas):
            raise ValueError("文本数量与元数据数量不一致")

        if not documents:
            raise ValueError("构建索引的文本不能为空")

        self.documents = documents
        self.metadatas = metadatas

        # 中文分词：将每段文本切分成词语
        self.tokenized_corpus = [
            [word.strip() for word in jieba.lcut(doc) if word.strip()]
            for doc in documents
        ]

        # 创建 BM25 索引
        self.bm25 = BM25Okapi(self.tokenized_corpus)

        return len(self.documents)

    def search(self, query, top_k=3):
        """根据关键词查询最相关的简历 Chunk。"""

        if not query or not query.strip():
            return []

        if self.bm25 is None:
            raise RuntimeError("请先调用 build_index() 构建索引")

        if top_k <= 0:
            return []

        # 对查询内容进行中文分词
        query_tokens = [
            word.strip()
            for word in jieba.lcut(query)
            if word.strip()
        ]

        if not query_tokens:
            return []

        # 获取每个 Chunk 的 BM25 分数
        scores = self.bm25.get_scores(query_tokens)

        # 按分数从高到低排序
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for index in ranked_indices[:top_k]:
            results.append({
                "id": self.metadatas[index].get("id"),
                "document": self.documents[index],
                "metadata": self.metadatas[index],
                "score": float(scores[index])
            })

        return results
