
"""
飞书 API 客户端模块
职责：
1. 初始化飞书 SDK 客户端
2. 使用 SDK 管理 Tenant Access Token
3. 发送文本消息
4. 处理 API 调用异常
"""

import json
import logging
import lark_oapi as lark


from lark_oapi.api.im.v1 import (
    CreateMessageRequest,
    CreateMessageRequestBody
)

from app.core.config import (
    FEISHU_APP_ID,
    FEISHU_APP_SECRET
)


logger = logging.getLogger(__name__)


# ====================================
# 1. 初始化飞书 SDK 客户端
# ====================================

def create_feishu_client():
    """创建飞书客户端。"""

    if not FEISHU_APP_ID:
        raise ValueError("FEISHU_APP_ID 未配置")

    if not FEISHU_APP_SECRET:
        raise ValueError("FEISHU_APP_SECRET 未配置")

    client = (
        lark.Client.builder()
        .app_id(FEISHU_APP_ID)
        .app_secret(FEISHU_APP_SECRET)
        .build()
    )

    return client


# ====================================
# 2. 创建全局客户端
# ====================================

feishu_client = create_feishu_client()


# ====================================
# 3. 发送飞书消息
# ====================================

def send_feishu_message(
    receive_id: str,
    content: str,
    receive_id_type: str = "open_id"
):
    """向飞书用户或群聊发送文本消息。"""

    try:

        message_content = json.dumps(
            {"text": content},
            ensure_ascii=False
        )

        request = (
            CreateMessageRequest.builder()
            .receive_id_type(receive_id_type)
            .request_body(
                CreateMessageRequestBody.builder()
                .receive_id(receive_id)
                .msg_type("text")
                .content(message_content)
                .build()
            )
            .build()
        )

        response = feishu_client.im.v1.message.create(
            request
        )

        if not response.success():

            logger.error(
                "飞书消息发送失败，code=%s，msg=%s",
                response.code,
                response.msg
            )

            return False

        logger.info(
            "飞书消息发送成功，receive_id_type=%s",
            receive_id_type
        )

        return True

    except Exception:

        logger.exception("调用飞书消息发送接口异常")

        return False
