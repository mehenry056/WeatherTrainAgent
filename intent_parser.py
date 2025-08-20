# intent_parser.py
from langchain_community.chat_models import ChatDeepseek
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage
import json
from loguru import logger
from config import DEEPSEEK_API_KEY, DEEPSEEK_MODEL


def parse_intent(input_text: str) -> dict:
    """使用 DeepSeek Reasoner 模型解析用户意图和条件"""
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content="""你是一个智能助手，解析用户输入，提取以下信息：
        - intent: 主意图（'weather' 或 'train'）
        - condition: 天气条件（例如‘天气好’定义为晴或多云）
        - train_info: 如果涉及火车票，返回 {'departure': str, 'destination': str, 'date': str}
        - city: 天气查询城市
        返回 JSON 格式，例如：
        {'intent': 'train', 'condition': '晴|多云', 'train_info': {'departure': '上海', 'destination': '北京', 'date': '2025-08-20'}, 'city': '北京'}
        示例：
        输入: “如果明天上海天气好，帮我查询上海到北京的火车票”
        输出: {'intent': 'train', 'condition': '晴|多云', 'train_info': {'departure': '上海', 'destination': '北京', 'date': '2025-08-20'}, 'city': '上海'}
        输入: “北京明天天气”
        输出: {'intent': 'weather', 'condition': None, 'train_info': None, 'city': '北京'}"""),
        HumanMessage(content=input_text)
    ])

    llm = ChatDeepseek(
        model=DEEPSEEK_MODEL,
        api_key=DEEPSEEK_API_KEY,
        temperature=0.7
    )

    try:
        response = llm.invoke(prompt)
        result = json.loads(response.content)
        result.setdefault("intent", "train")
        result.setdefault("condition", None)
        result.setdefault("train_info", None)
        result.setdefault("city", None)
        logger.info(f"意图解析结果: {result}")
        return result
    except json.JSONDecodeError:
        logger.error("DeepSeek 返回非 JSON 格式")
        return {"intent": "train", "condition": None, "train_info": None, "city": None}
    except Exception as e:
        logger.error(f"意图解析失败: {str(e)}")
        return {"intent": "train", "condition": None, "train_info": None, "city": None}