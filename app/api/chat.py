
import json
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.services.llm_service import chat_stream


logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    """流式聊天接口的请求参数。"""

    prompt: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="用户提出的问题"
    )

    system_prompt: str = Field(
        default="你是 TalentLens 项目的专业 AI 助手。",
        max_length=5000,
        description="系统提示词"
    )

    temperature: float = Field(
        default=0.2,
        ge=0,
        le=2,
        description="模型回答的随机程度"
    )

    max_tokens: int = Field(
        default=2000,
        ge=1,
        le=393216,
        description="模型回答的最大 Token 数"
    )


@router.post("/chat/stream")
def chat_stream_api(request: ChatRequest):
    """
    DeepSeek 流式聊天接口。

    将模型生成的内容转换为 SSE 格式，
    逐段返回给客户端。
    """

    if not request.prompt.strip():
        from fastapi import HTTPException
        raise HTTPException(
            status_code=400,
            detail="用户问题不能为空"
        )

    def event_generator():
        """逐段生成 SSE 事件。"""

        try:
            for content in chat_stream(
                prompt=request.prompt,
                system_prompt=request.system_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            ):
                data = json.dumps(
                    {"content": content},
                    ensure_ascii=False
                )

                yield f"data: {data}\n\n"

            # 通知客户端：本次回答已经结束
            yield "event: done\ndata: [DONE]\n\n"

        except Exception:
            logger.exception("DeepSeek 流式接口调用失败")

            error_data = json.dumps(
                {"message": "模型服务暂时不可用，请稍后重试。"},
                ensure_ascii=False
            )

            yield f"event: error\ndata: {error_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
