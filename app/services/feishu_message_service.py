
import json
import logging
import re

from app.integrations.feishu_client import send_feishu_message
from app.services.weather_service import get_weather
from app.services.llm_service import chat_completion


logger = logging.getLogger(__name__)


# ====================================
# 1. 判断是否为天气问题
# ====================================

WEATHER_KEYWORDS = [
    "天气", "气温", "温度", "下雨", "下雪",
    "降雨", "天气预报", "风力", "湿度"
]


# 暂时支持的常见城市
CITY_NAMES = [
    "北京", "上海", "广州", "深圳", "杭州",
    "成都", "重庆", "武汉", "南京", "天津",
    "苏州", "西安", "长沙", "郑州", "青岛",
    "厦门", "福州", "济南", "合肥", "昆明",
    "贵阳", "南宁", "海口", "哈尔滨", "长春",
    "沈阳", "大连", "宁波", "无锡", "东莞",
    "佛山", "珠海", "三亚", "兰州", "乌鲁木齐",
    "拉萨", "呼和浩特", "石家庄", "太原", "南昌"
]


def is_weather_question(question: str) -> bool:
    """判断用户问题是否属于天气查询。"""

    return any(
        keyword in question
        for keyword in WEATHER_KEYWORDS
    )


def extract_city(question: str):
    """从用户问题中提取城市名称。"""

    # 优先匹配常见城市
    for city in sorted(CITY_NAMES, key=len, reverse=True):
        if city in question:
            return city

    # 其次匹配带有行政区划后缀的城市名称
    match = re.search(
        r"([\u4e00-\u9fff]{2,6})(?:市|州|地区|盟)",
        question
    )

    if match:
        return match.group(1)

    return None


def extract_date_type(question: str) -> str:
    """提取天气查询日期。"""

    if "明天" in question:
        return "tomorrow"

    return "today"


# ====================================
# 2. 处理天气问题
# ====================================

def handle_weather_question(question: str) -> str:
    """获取真实天气数据，并交给 DeepSeek 组织回答。"""

    city = extract_city(question)

    if not city:
        return "请告诉我需要查询的城市，例如：北京明天天气怎么样？"

    date_type = extract_date_type(question)

    # 第一步：调用天气服务获取真实数据
    weather_data = get_weather(
        city=city,
        date_type=date_type
    )

    # 第二步：将天气数据整理为 JSON 文本
    weather_json = json.dumps(
        weather_data,
        ensure_ascii=False,
        indent=2
    )

    # 第三步：构建 Prompt
    prompt = f"""
用户的问题：
{question}

天气查询结果：
{weather_json}

请根据以上天气数据回答用户的问题。

要求：
1. 只能依据提供的天气数据回答。
2. 不允许编造温度、降水、湿度或风速。
3. 使用自然、简洁的中文回答。
4. 可以适当给出出行建议，但必须有天气数据依据。
5. 如果数据中没有某项信息，请明确说明暂未提供。
"""

    system_prompt = """
你是一个天气查询助手。

你的任务是根据程序提供的真实天气数据回答用户问题。

必须遵守：
1. 不得编造天气信息。
2. 不得使用自身记忆代替本次查询的数据。
3. 回答应当清晰、自然、简洁。
"""

    # 第四步：调用已有 DeepSeek 服务
    answer = chat_completion(
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=0.2,
        max_tokens=1000
    )

    return answer


# ====================================
# 3. 判断公司制度问题
# ====================================

POLICY_KEYWORDS = [
    "制度", "请假", "考勤", "报销",
    "加班", "年假", "休假", "离职",
    "入职", "福利", "员工手册", "规章"
]


def is_policy_question(question: str) -> bool:
    """判断是否属于公司制度问题。"""

    return any(
        keyword in question
        for keyword in POLICY_KEYWORDS
    )


# ====================================
# 4. 处理普通业务问题
# ====================================

def handle_business_question(question: str) -> str:
    """调用已有的人才或制度 RAG 服务。"""

    if is_policy_question(question):

        from app.rag.policy_rag_service import policy_rag_service

        result = policy_rag_service.ask(question)

    else:

        from app.rag.rag_service import rag_service

        result = rag_service.ask(question)

    return result["answer"]


# ====================================
# 5. 统一处理飞书消息
# ====================================

# ====================================
# 5. 使用 LangGraph 统一处理飞书消息
# ====================================

def process_feishu_message(
    feishu_open_id: str,
    question: str
):
    """
    使用 LangGraph 处理飞书用户发送的问题，
    并将回答发送回飞书。
    """

    try:

        if not question or not question.strip():

            answer = "请输入有效的问题。"

        else:

            question = question.strip()

            # 复用原有的天气城市提取和日期提取函数
            city = extract_city(question) or ""
            date_type = extract_date_type(question)

            # 局部导入，避免不必要的模块循环依赖
            from app.workflows.talentlens_graph import ask_with_graph

            # 统一交给 LangGraph 判断问题类型并执行对应节点
            answer = ask_with_graph(
                question=question,
                city=city,
                date_type=date_type
            )

        # 保留原有飞书消息发送逻辑
        send_feishu_message(
            receive_id=feishu_open_id,
            content=answer,
            receive_id_type="open_id"
        )

        logger.info(
            "飞书消息处理完成，open_id=%s",
            feishu_open_id
        )

        return answer

    except Exception:

        logger.exception("飞书消息处理失败")

        error_answer = (
            "抱歉，处理你的问题时出现了异常，"
            "请稍后重试。"
        )

        send_feishu_message(
            receive_id=feishu_open_id,
            content=error_answer,
            receive_id_type="open_id"
        )

        return error_answer
