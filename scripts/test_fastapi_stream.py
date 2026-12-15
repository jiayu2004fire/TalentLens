
import json
import requests


API_URL = "http://127.0.0.1:8000/api/chat/stream"


def main():
    payload = {
        "prompt": "请用通俗易懂的语言介绍 RAG 技术，以及它在人才简历检索中的作用。",
        "system_prompt": "你是 TalentLens 项目的专业 AI 助手。",
        "temperature": 0.2,
        "max_tokens": 2000
    }

    print("========== FastAPI 流式接口测试 ==========\n")

    try:
        with requests.post(
            API_URL,
            json=payload,
            stream=True,
            timeout=(10, 180)
        ) as response:

            response.raise_for_status()

            print("接口连接成功，开始接收回答：\n")

            for line in response.iter_lines(decode_unicode=True):

                if not line:
                    continue

                if isinstance(line, bytes):
                    line = line.decode("utf-8")

                if line.startswith("data:"):
                    data = line[len("data:"):].strip()

                    if data == "[DONE]":
                        print("\n\n========== 回答结束 ==========")
                        break

                    content = json.loads(data).get("content", "")
                    print(content, end="", flush=True)

                elif line.startswith("event: error"):
                    print("\n模型服务发生错误。")

    except requests.exceptions.RequestException as e:
        print(f"\n接口请求失败：{e}")

    except json.JSONDecodeError as e:
        print(f"\n响应 JSON 解析失败：{e}")


if __name__ == "__main__":
    main()
