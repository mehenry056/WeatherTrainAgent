# weather_agent.py
import requests
from loguru import logger
from config import QWEATHER_API_KEY, QWEATHER_BASE_URL

def query_weather(city: str, date: str) -> dict:
    """查询指定城市和日期的天气"""
    params = {
        "location": city,
        "key": QWEATHER_API_KEY
    }
    try:
        response = requests.get(QWEATHER_BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()
        if data["code"] == "200":
            for daily in data["daily"]:
                if daily["fxDate"] == date:
                    return {
                        "status": "success",
                        "text": daily["textDay"],
                        "temp": daily["tempMax"],
                        "humidity": daily["humidity"]
                    }
            return {"status": "error", "message": f"未找到 {date} 的天气数据"}
        return {"status": "error", "message": f"API 返回错误: {data['code']}"}
    except Exception as e:
        logger.error(f"天气查询失败: {str(e)}")
        return {"status": "error", "message": str(e)}