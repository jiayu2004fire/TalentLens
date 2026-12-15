
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """负责将文本转换为向量。"""

    def __init__(self):
        self.model = SentenceTransformer(
            "BAAI/bge-small-zh-v1.5"
        )

    def encode(self, texts):
        """将文本列表转换为向量列表。"""
        vectors = self.model.encode(
            texts,
            normalize_embeddings=True
        )
        return vectors.tolist()
