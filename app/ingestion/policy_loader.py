
from pathlib import Path

from app.ingestion.parser import parse_file
from app.ingestion.cleaner import clean_text


# 制度文件所在目录
POLICY_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "raw"
    / "policies"
)

# 本阶段需要处理的制度文件
POLICY_FILES = [
    "请假管理制度.pdf",
    "报销管理制度.docx",
    "员工考勤制度.pdf"
]


def load_policy_documents():
    """
    加载公司制度文件，并完成文本解析和清洗。

    返回：
        [
            {
                "source_file": 文件名称,
                "content": 清洗后的文本,
                "document_type": "policy"
            }
        ]
    """

    documents = []

    for filename in POLICY_FILES:

        file_path = POLICY_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"制度文件不存在：{file_path}"
            )

        # 1. 解析文件
        raw_text = parse_file(file_path)

        # 2. 清洗文本
        cleaned_text = clean_text(raw_text)

        if not cleaned_text:
            raise ValueError(
                f"制度文件解析结果为空：{filename}"
            )

        # 3. 保存文本及来源信息
        documents.append({
            "source_file": filename,
            "content": cleaned_text,
            "document_type": "policy"
        })

        print(f"解析成功：{filename}")
        print(f"文本长度：{len(cleaned_text)}")

    return documents


if __name__ == "__main__":

    policy_documents = load_policy_documents()

    print("\n制度文件解析完成！")
    print(f"成功解析文件数量：{len(policy_documents)}")

    for document in policy_documents:
        print("\n文件名称：", document["source_file"])
        print("文本预览：")
        print(document["content"][:200])
        print("-" * 40)
