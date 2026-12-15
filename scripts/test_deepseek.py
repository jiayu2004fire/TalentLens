
import sys
from pathlib import Path

# 将项目根目录加入 Python 模块搜索路径
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.services.llm_service import chat_completion


def main():
    try:
        result = chat_completion(
            prompt="请用通俗易懂的语言介绍一下 RAG 技术。",
            system_prompt="你是 TalentLens 项目的专业 AI 助手。"
        )

        print("\n========== DeepSeek 回答 ==========")
        print(result)
        print("\n========== API 调用成功 ==========")

    except Exception as e:
        print("\n========== API 调用失败 ==========")
        print(f"错误类型：{type(e).__name__}")
        print(f"错误信息：{e}")


if __name__ == "__main__":
    main()
