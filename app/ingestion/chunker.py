
from langchain_text_splitters import RecursiveCharacterTextSplitter


class ResumeChunker:
    """负责将简历文本切分为多个文本块。"""

    def __init__(
        self,
        chunk_size=500,
        chunk_overlap=80
    ):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,

            # 优先按照自然语言边界切分
            separators=[
                "\n\n",
                "\n",
                "。",
                "！",
                "？",
                "；",
                "，",
                "、",
                " ",
                ""
            ],

            # 按字符计算文本长度
            length_function=len
        )

    def split_text(self, text):
        """将一段简历文本切分为多个文本块。"""

        if not isinstance(text, str):
            raise TypeError("简历文本必须是字符串")

        text = text.strip()

        if not text:
            return []

        chunks = self.splitter.split_text(text)

        return chunks
