
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.rag.rag_service import rag_service
from app.rag.policy_rag_service import policy_rag_service
from app.services.weather_service import get_weather
from app.services.langchain_service import ask_with_langchain


# 1. 定义工作流共享状态
class TalentLensState(TypedDict):
    question: str
    intent: str
    answer: str
    city: str
    date_type: str


# 2. 意图识别节点
def route_node(state: TalentLensState):
    question = state["question"]

    weather_keywords = [
        "天气", "气温", "温度", "下雨", "下雪",
        "降雨", "天气预报", "风力", "湿度"
    ]

    policy_keywords = [
        "制度", "请假", "考勤", "报销",
        "加班", "年假", "休假", "离职",
        "入职", "福利", "员工手册", "规章"
    ]

    if any(word in question for word in weather_keywords):
        intent = "weather"

    elif any(word in question for word in policy_keywords):
        intent = "policy"

    else:
        intent = "talent"

    return {"intent": intent}


# 3. 人才查询节点
def talent_node(state: TalentLensState):
    result = rag_service.ask(state["question"])
    return {"answer": result["answer"]}


# 4. 公司制度查询节点
def policy_node(state: TalentLensState):
    result = policy_rag_service.ask(
        state["question"],
        top_k=3
    )
    return {"answer": result["answer"]}


# 5. 天气查询节点
def weather_node(state: TalentLensState):
    city = state.get("city", "")
    date_type = state.get("date_type", "today")

    if not city:
        return {"answer": "请提供需要查询天气的城市。"}

    weather_result = get_weather(
        city=city,
        date_type=date_type
    )

    answer = ask_with_langchain(
        f"请根据以下天气数据，用简洁中文回答用户问题："
        f"{state['question']}\n天气数据：{weather_result}"
    )

    return {"answer": answer}


# 6. 根据意图选择执行节点
def select_node(state: TalentLensState):
    return state["intent"]


# 7. 创建工作流
def create_talentlens_graph():

    workflow = StateGraph(TalentLensState)

    workflow.add_node("route", route_node)
    workflow.add_node("talent", talent_node)
    workflow.add_node("policy", policy_node)
    workflow.add_node("weather", weather_node)

    workflow.add_edge(START, "route")

    workflow.add_conditional_edges(
        "route",
        select_node,
        {
            "talent": "talent",
            "policy": "policy",
            "weather": "weather"
        }
    )

    workflow.add_edge("talent", END)
    workflow.add_edge("policy", END)
    workflow.add_edge("weather", END)

    return workflow.compile()


# 8. 对外提供统一调用入口
talentlens_graph = create_talentlens_graph()


def ask_with_graph(
    question: str,
    city: str = "",
    date_type: str = "today"
) -> str:

    result = talentlens_graph.invoke({
        "question": question,
        "intent": "",
        "answer": "",
        "city": city,
        "date_type": date_type
    })

    return result["answer"]
