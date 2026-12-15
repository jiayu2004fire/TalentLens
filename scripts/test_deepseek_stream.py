
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.services.llm_service import chat_stream


def main():
    prompt = "请用通俗易懂的语言介绍 RAG 技术，并说明它在人才简历检索中的作用。"

    print("========== DeepSeek 流式回答 ==========\n")

    try:
        for content in chat_stream(
            prompt=prompt,
            system_prompt="你是 TalentLens 项目的专业 AI 助手。",
            temperature=0.2,
            max_tokens=2000
        ):
            # end="" 表示不额外换行
            # flush=True 表示立即刷新终端输出
            print(content, end="", flush=True)

        print("\n\n========== 流式输出完成 ==========")

    except Exception as e:
        print("\n\n========== 流式调用失败 ==========")
        print(f"错误类型：{type(e).__name__}")
        print(f"错误信息：{e}")


if __name__ == "__main__":
    main()
