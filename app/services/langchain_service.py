
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.core.config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL
)


def create_langchain_chain():
    """创建 LangChain 大模型调用链"""

    if not DEEPSEEK_API_KEY:
        raise ValueError("未配置 DEEPSEEK_API_KEY")

    # 1. 创建 DeepSeek 模型连接
    llm = ChatOpenAI(
        model=DEEPSEEK_MODEL,
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
        temperature=0.2,
        timeout=60
    )

    # 2. 创建提示词模板
    prompt = PromptTemplate.from_template(
        "你是 TalentLens 智能助手，请简洁、准确地回答用户问题。\n"
        "用户问题：{question}"
    )

    # 3. 创建输出解析器
    output_parser = StrOutputParser()

    # 4. 连接组件，形成 Chain
    chain = prompt | llm | output_parser

    return chain


def ask_with_langchain(question: str) -> str:
    """使用 LangChain 调用 DeepSeek"""

    if not question or not question.strip():
        raise ValueError("用户问题不能为空")

    chain = create_langchain_chain()

    return chain.invoke({
        "question": question
    })
