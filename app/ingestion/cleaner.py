import re

def clean_text(text: str) -> str:
    """
    简历文本规则清洗。
    处理内容：
    1. 处理空值
    2. 统一换行符
    3. 删除不可见控制字符
    4. 清理多余空格和制表符
    5. 删除连续空行
    6. 删除首尾空白
    Args:
        text: parser.py 返回的原始简历文本
    Returns:
        str: 清洗后的简历文本
    """

    # 1. 处理空值和非字符串输入
    if not isinstance(text, str) or not text.strip():
        return ""

    # 2. 统一不同系统的换行符
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 3. 删除不可见控制字符，保留换行和制表符
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    # 4. 清理每一行的多余空格和制表符
    lines = [
        re.sub(r"[ \t]+", " ", line).strip()
        for line in text.split("\n")
    ]

    # 5. 删除连续空行，最多保留一个空行
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))

    # 6. 删除文本首尾空白
    return text.strip()
