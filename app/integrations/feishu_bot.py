import json
import os
import time

import lark_oapi as lark
from dotenv import load_dotenv
from app.services.feishu_message_service import process_feishu_message
from collections import deque
from threading import Lock
from app.database.vector_store import vector_store


# =====================================
# 1. 加载项目根目录中的 .env
# =====================================

# 当前文件位于 app/integrations/feishu_bot.py
# parents[2] 表示向上找到项目根目录
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)


# =====================================
# 2. 读取飞书应用凭证
# =====================================

FEISHU_APP_ID = os.getenv("FEISHU_APP_ID")
FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET")
# 记录机器人启动时间（毫秒）
BOT_START_TIME = int(time.time() * 1000)


# =====================================
# 3. 定义消息事件处理函数
# =====================================


def do_p2_im_message_receive_v1(
    data: lark.im.v1.P2ImMessageReceiveV1
):
    """
    接收并解析飞书消息事件。

    当前阶段：
    1. 提取发送者 open_id
    2. 提取消息 message_id
    3. 判断消息类型
    4. 提取文本消息内容
    """

    print("\n========== 收到飞书消息 ==========")

    try:
        # 1. 获取事件主体
        event = data.event

        # 2. 获取发送者信息
        sender = event.sender
        sender_id = sender.sender_id

        # 3. 获取用户 open_id
        open_id = sender_id.open_id

        # 4. 获取消息对象
        message = event.message

        # 忽略非用户发送的消息
        if sender.sender_type != "user":
            print("检测到非用户发送的消息，忽略。")
            return

        # 忽略机器人启动之前创建的历史消息
        message_create_time = int(message.create_time)

        if message_create_time < BOT_START_TIME:
            print("检测到机器人启动前的历史消息，忽略。")
            return

        # 5. 提取消息基本信息
        message_id = message.message_id
        message_type = message.message_type
        chat_id = message.chat_id

        print(f"用户 open_id：{open_id}")
        print(f"消息 ID：{message_id}")
        print(f"消息类型：{message_type}")
        print(f"会话 ID：{chat_id}")

        # 6. 判断消息类型
        if message_type != "text":
            print("当前只处理文本消息，暂不处理其他类型。")
            return

        # 7. 获取 content 字符串
        content = message.content

        # 8. 将 JSON 字符串转换成 Python 字典
        content_dict = json.loads(content)

        # 9. 提取真正的文本内容
        user_text = content_dict.get("text", "").strip()

        if not user_text:
            print("消息文本为空，忽略本次消息。")
            return

        # 10. 检查消息是否重复
        if is_duplicate_message(message_id):
            print(f"检测到重复消息，跳过处理。消息 ID：{message_id}")
            return

        print(f"用户发送的内容：{user_text}")

        # 调用业务服务，处理用户问题并通过飞书回复
        if user_text:
            process_feishu_message(
                feishu_open_id=open_id,
                question=user_text
            )

        print("========== 消息解析成功 ==========\n")


    except Exception as e:
        print(f"消息解析失败：{e}")



# =====================================
# 飞书消息去重（支持重启后保留记录）
# =====================================

# 保存消息 ID 的文件，位于项目根目录
PROCESSED_MESSAGES_FILE = os.path.join(
    BASE_DIR,
    "processed_feishu_messages.json"
)

# 已处理消息 ID 集合
_processed_message_ids = set()

# 保存消息 ID 的顺序
_processed_message_queue = deque()

# 防止多个回调同时检查和写入
_message_lock = Lock()

# 最多保留最近 5000 条消息记录
MAX_PROCESSED_MESSAGES = 5000


def load_processed_messages():
    """机器人启动时，从本地文件加载历史消息 ID。"""

    global _processed_message_ids
    global _processed_message_queue

    if not os.path.exists(PROCESSED_MESSAGES_FILE):
        print("未找到历史去重记录，将创建新记录。")
        return

    try:
        with open(
            PROCESSED_MESSAGES_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            message_ids = json.load(file)

        if not isinstance(message_ids, list):
            raise ValueError("消息去重文件格式不正确")

        # 只保留最近 5000 条
        message_ids = message_ids[-MAX_PROCESSED_MESSAGES:]

        _processed_message_queue = deque(message_ids)
        _processed_message_ids = set(message_ids)

        print(
            f"历史消息去重记录加载成功，"
            f"共 {len(_processed_message_ids)} 条。"
        )

    except Exception as e:
        print(f"加载历史消息去重记录失败：{e}")


def save_processed_messages():
    """将当前消息 ID 记录持久化到本地文件。"""

    temp_file = PROCESSED_MESSAGES_FILE + ".tmp"

    with open(
        temp_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            list(_processed_message_queue),
            file,
            ensure_ascii=False,
            indent=2
        )

    # 使用原子替换，避免文件写入中断导致记录文件损坏
    os.replace(temp_file, PROCESSED_MESSAGES_FILE)


def is_duplicate_message(message_id: str) -> bool:
    """判断消息是否已经处理过，并持久化去重记录。"""

    if not message_id:
        return False

    with _message_lock:

        if message_id in _processed_message_ids:
            return True

        _processed_message_ids.add(message_id)
        _processed_message_queue.append(message_id)

        # 超出上限时，删除最早的记录
        if len(_processed_message_queue) > MAX_PROCESSED_MESSAGES:

            old_message_id = _processed_message_queue.popleft()

            _processed_message_ids.discard(old_message_id)

        try:
            save_processed_messages()

        except Exception as e:
            print(f"保存消息去重记录失败：{e}")

        return False




def is_duplicate_message(message_id: str) -> bool:
    """判断消息是否已经处理过，并持久化去重记录。"""

    if not message_id:
        return False

    with _message_lock:

        if message_id in _processed_message_ids:
            return True

        _processed_message_ids.add(message_id)
        _processed_message_queue.append(message_id)

        # 超出上限时，删除最早的记录
        if len(_processed_message_queue) > MAX_PROCESSED_MESSAGES:

            old_message_id = _processed_message_queue.popleft()

            _processed_message_ids.discard(old_message_id)

        try:
            # 保存消息 ID，确保机器人重启后仍能去重
            save_processed_messages()

        except Exception as e:
            print(f"保存消息去重记录失败：{e}")

        return False


# =====================================
# 4. 注册飞书消息事件
# =====================================

event_handler = (
    lark.EventDispatcherHandler.builder("", "")
    .register_p2_im_message_receive_v1(
        do_p2_im_message_receive_v1
    )
    .build()
)


# =====================================
# 5. 创建 WebSocket 长连接客户端
# =====================================

def start_feishu_bot():

    # 加载历史消息去重记录
    load_processed_messages()

    # 检查环境变量是否读取成功
    if not FEISHU_APP_ID or not FEISHU_APP_SECRET:
        raise ValueError(
            "没有读取到 FEISHU_APP_ID 或 FEISHU_APP_SECRET，"
            "请检查项目根目录下的 .env 文件。"
        )

    # 创建飞书 WebSocket 客户端
    ws_client = lark.ws.Client(
        FEISHU_APP_ID,
        FEISHU_APP_SECRET,
        event_handler=event_handler,
        log_level=lark.LogLevel.DEBUG
    )

    print("TalentLens 飞书机器人正在启动...")
    print("等待飞书消息事件...")

    # 启动长连接
    ws_client.start()


# =====================================
# 6. 程序入口
# =====================================

if __name__ == "__main__":
    start_feishu_bot()
