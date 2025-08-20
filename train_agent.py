# train_agent.py
from mcp_client import MCPClient
from loguru import logger
from config import MCP_SERVER_URL

mcp_client = MCPClient(MCP_SERVER_URL)

def query_train_tickets(departure: str, destination: str, date: str) -> dict:
    """查询火车票"""
    try:
        query = {
            "from_station": departure,
            "to_station": destination,
            "date": date
        }
        result = mcp_client.query_tickets(query)
        if result["status"] == "success":
            logger.info(f"火车票查询成功: {departure} 到 {destination}, {date}")
            return result
        logger.error(f"火车票查询失败: {result['message']}")
        return result
    except Exception as e:
        logger.error(f"火车票查询错误: {str(e)}")
        return {"status": "error", "message": str(e)}

def book_train_ticket(train_no: str, passenger_info: dict) -> dict:
    """预定火车票（假设 MCP Server 支持）"""
    try:
        booking = {
            "train_no": train_no,
            "passenger_info": passenger_info
        }
        result = mcp_client.book_ticket(booking)
        if result["status"] == "success":
            logger.info(f"火车票预定成功: {train_no}")
            return result
        logger.error(f"火车票预定失败: {result['message']}")
        return result
    except Exception as e:
        logger.error(f"火车票预定错误: {str(e)}")
        return {"status": "error", "message": str(e)}