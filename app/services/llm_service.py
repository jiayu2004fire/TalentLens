
import json
import requests

from app.core.config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL
)


def chat_completion(
    prompt: str,
    system_prompt: str = "你是一个专业的企业智能助手。",
    temperature: float = 0.2,
    max_tokens: int = 1000,
    json_mode: bool = False
):
    """
    调用 DeepSeek API。

    json_mode=False：返回普通文本
    json_mode=True：启用 JSON Output，返回 JSON 字符串
    """

    if not DEEPSEEK_API_KEY:
        raise ValueError("未配置 DEEPSEEK_API_KEY")

    if not prompt or not prompt.strip():
        raise ValueError("用户问题不能为空")

    if not 0 <= temperature <= 2:
        raise ValueError("temperature 必须在 0 到 2 之间")

    if not isinstance(max_tokens, int) or not 1 <= max_tokens <= 393216:
        raise ValueError("max_tokens 必须是 1 到 393216 之间的整数")

    url = f"{DEEPSEEK_BASE_URL.rstrip('/')}/chat/completions"

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    # 根据需要启用 JSON 输出
    if json_mode:
        payload["response_format"] = {
            "type": "json_object"
        }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=(5, 60)
        )

        response.raise_for_status()
        result = response.json()

        choice = result["choices"][0]
        answer = choice["message"]["content"]
        finish_reason = choice.get("finish_reason")

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("DeepSeek 返回内容为空")

        if finish_reason == "length":
            raise ValueError(
                "模型输出达到 max_tokens 限制，内容可能不完整，请适当提高 max_tokens"
            )

        return answer

    except requests.exceptions.Timeout as e:
        raise RuntimeError("DeepSeek API 请求超时") from e

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code
        error_detail = e.response.text[:1000]

        raise RuntimeError(
            f"DeepSeek HTTP 请求失败，状态码：{status_code}，"
            f"错误信息：{error_detail}"
        ) from e

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"DeepSeek 网络请求失败：{e}") from e

    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError("DeepSeek 返回的数据结构不符合预期") from e


def parse_json_response(content: str) -> dict:
    """
    将模型返回的 JSON 字符串转换为 Python 字典。
    """

    if not content or not content.strip():
        raise ValueError("JSON 内容不能为空")

    content = content.strip()

    # 兼容模型偶尔返回 Markdown 代码围栏的情况
    if content.startswith("```"):
        lines = content.splitlines()

        if lines[-1].strip() == "```":
            lines = lines[:-1]

        if lines[0].strip().startswith("```"):
            lines = lines[1:]

        content = "\n".join(lines).strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"模型返回的内容不是合法 JSON：{e}") from e

    if not isinstance(data, dict):
        raise ValueError("模型返回的 JSON 顶层必须是对象")

    return data


def chat_stream(
    prompt: str,
    system_prompt: str = "你是一个专业的企业智能助手。",
    temperature: float = 0.2,
    max_tokens: int = 2000
):
    """
    调用 DeepSeek 流式接口，逐段返回模型回答。
    这是一个生成器函数，每次 yield 一段文本。
    """

    if not DEEPSEEK_API_KEY:
        raise ValueError("未配置 DEEPSEEK_API_KEY")

    if not prompt or not prompt.strip():
        raise ValueError("用户问题不能为空")

    if not 0 <= temperature <= 2:
        raise ValueError("temperature 必须在 0 到 2 之间")

    if not isinstance(max_tokens, int) or not 1 <= max_tokens <= 393216:
        raise ValueError("max_tokens 必须是 1 到 393216 之间的整数")

    url = f"{DEEPSEEK_BASE_URL.rstrip('/')}/chat/completions"

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": True #告诉 DeepSeek 使用流式响应
    }

    try:
        with requests.post(
            url,
            headers=headers,
            json=payload,
            stream=True, #告诉 Python requests 不要一次性读取整个响应体，而是按需读取
            timeout=(10, 120) #表示连接超时 10 秒、读取数据时的超时 120 秒。
        ) as response:

            response.raise_for_status()

            # 逐行读取服务器返回的 SSE 数据
            for line in response.iter_lines(decode_unicode=True):

                if not line:
                    continue

                # 兼容返回 bytes 的情况
                if isinstance(line, bytes):
                    line = line.decode("utf-8")

                line = line.strip()

                # 只处理 data: 开头的数据
                if not line.startswith("data:"):
                    continue

                data = line[len("data:"):].strip()

                # 收到结束标记，停止读取
                if data == "[DONE]":
                    break

                # 解析当前 SSE 数据
                try:
                    chunk = json.loads(data)
                except json.JSONDecodeError as e:
                    raise RuntimeError(
                        "DeepSeek 流式数据 JSON 解析失败"
                    ) from e

                # 提取本次返回的文字片段
                choices = chunk.get("choices", [])

                if not choices:
                    continue

                delta = choices[0].get("delta", {})
                content = delta.get("content")

                if content:
                    yield content

    except requests.exceptions.Timeout as e:
        raise RuntimeError("DeepSeek 流式请求超时") from e

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code
        error_detail = e.response.text[:1000]

        raise RuntimeError(
            f"DeepSeek 流式请求失败，状态码：{status_code}，"
            f"错误信息：{error_detail}"
        ) from e

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"DeepSeek 流式网络请求失败：{e}") from e
