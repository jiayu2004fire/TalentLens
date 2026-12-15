
import chromadb

from app.core.config import CHROMA_PERSIST_DIR


class ChromaService:
    """负责初始化和管理 ChromaDB 向量数据库。"""

    def __init__(self):
        # 创建本地持久化客户端
        self.client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR
        )

        # 创建或获取人才简历集合
        self.talent_collection = (
            self.client.get_or_create_collection(
                name="talent_resumes",
                metadata={
                    "description": "人才简历文本向量库"
                },
                embedding_function=None
            )
        )

        # 创建或获取公司制度集合
        self.policy_collection = (
            self.client.get_or_create_collection(
                name="company_policies",
                metadata={
                    "description": "公司制度文本向量库"
                },
                embedding_function=None
            )
        )


# 创建统一的数据库服务实例
chroma_service = ChromaService()
