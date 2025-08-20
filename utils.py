# utils.py
from dateutil.parser import parse
from datetime import datetime, timedelta
import re

def parse_date(text: str) -> str:
    """解析日期，支持‘今天’、‘明天’等自然语言"""
    text = text.lower()
    today = datetime.now()
    if "今天" in text:
        return today.strftime("%Y-%m-%d")
    elif "明天" in text:
        return (today + timedelta(days=1)).strftime("%Y-%m-%d")
    else:
        match = re.search(r"\d{4}-\d{2}-\d{2}", text)
        if match:
            return match.group(0)
        try:
            date = parse(text, fuzzy=True)
            return date.strftime("%Y-%m-%d")
        except ValueError:
            return (today + timedelta(days=1)).strftime("%Y-%m-%d")  # 默认明天

def extract_city(text: str) -> str:
    """提取城市名，简单实现，可用 LLM 增强"""
    for city in ["北京", "上海", "广州", "深圳"]:  # 可扩展城市列表
        if city in text:
            return city
    return "上海"  # 默认城市

def extract_train_info(text: str) -> tuple:
    """提取火车票信息：出发地、目的地、日期"""
    parts = re.split(r"到|的", text)
    departure = extract_city(parts[0])
    destination = extract_city(parts[1] if len(parts) > 1 else text)
    date = parse_date(text)
    return departure, destination, date