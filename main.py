# main.py
from langgraph.graph import StateGraph, END
from typing import Dict, Any, TypedDict
from loguru import logger
from intent_parser import parse_intent
from weather_agent import query_weather
from train_agent import query_train_tickets, book_train_ticket


# 定义状态
class AgentState(TypedDict):
    input: str
    intent: str
    condition: str
    train_info: Dict[str, str]
    city: str
    response: str
    context: Dict[str, Any]


# 意图识别节点
def intent_node(state: AgentState) -> AgentState:
    parsed = parse_intent(state["input"])
    state["intent"] = parsed["intent"]
    state["condition"] = parsed["condition"]
    state["train_info"] = parsed["train_info"]
    state["city"] = parsed["city"]
    return state


# 天气检查节点
def weather_check_node(state: AgentState) -> AgentState:
    if state["intent"] != "train" or not state["condition"]:
        state["response"] = "无需检查天气，直接执行火车票查询"
        return state

    weather = query_weather(state["city"], state["train_info"]["date"])
    if weather["status"] == "success":
        good_weather = weather["text"] in ["晴", "多云"]
        if good_weather:
            state[
                "response"] = f"{state['city']} {state['train_info']['date']} 天气：{weather['text']}，满足条件，将查询火车票"
            state["context"]["weather_satisfied"] = True
        else:
            state[
                "response"] = f"{state['city']} {state['train_info']['date']} 天气：{weather['text']}，不满足条件，取消火车票查询"
            state["context"]["weather_satisfied"] = False
    else:
        state["response"] = f"天气查询失败：{weather['message']}"
        state["context"]["weather_satisfied"] = False
    return state


# 火车票查询和预定节点
def train_node(state: AgentState) -> AgentState:
    if state["intent"] != "train":
        state["response"] = "无需查询火车票"
        return state
    if state["condition"] and not state["context"].get("weather_satisfied", False):
        return state

    train_info = state["train_info"]
    tickets = query_train_tickets(
        train_info["departure"],
        train_info["destination"],
        train_info["date"]
    )

    if tickets["status"] == "success":
        ticket_list = tickets["data"]["tickets"][:3]
        state[
            "response"] = f"从 {train_info['departure']} 到 {train_info['destination']} 的火车票（{train_info['date']}）：\n"
        for ticket in ticket_list:
            state["response"] += f"车次：{ticket['train_no']}，出发时间：{ticket['start_time']}，票价：{ticket['price']}\n"

        passenger_info = {"name": "示例乘客", "id": "123456789012345678"}
        booking = book_train_ticket(ticket_list[0]["train_no"], passenger_info)
        if booking["status"] == "success":
            state["response"] += f"已成功预定车次 {ticket_list[0]['train_no']}"
        else:
            state["response"] += f"预定失败：{booking['message']}"
    else:
        state["response"] = f"火车票查询失败：{tickets['message']}"
    return state


# 路由函数
def router(state: AgentState) -> str:
    if state["intent"] == "weather":
        return END
    if state["condition"]:
        return "weather_check"
    return "train"


# 构建工作流
def build_workflow():
    workflow = StateGraph(AgentState)

    workflow.add_node("intent", intent_node)
    workflow.add_node("weather_check", weather_check_node)
    workflow.add_node("train", train_node)

    workflow.set_entry_point("intent")

    workflow.add_conditional_edges(
        "intent",
        router,
        {
            "weather_check": "weather_check",
            "train": "train",
            END: END
        }
    )

    workflow.add_edge("weather_check", "train")
    workflow.add_edge("train", END)

    return workflow.compile()


# 主函数
def main():
    app = build_workflow()

    test_inputs = [
        "如果明天上海天气好，帮我查询并预定上海到北京的火车票",
        "北京明天天气",
        "从广州到深圳的火车票，2025-08-20"
    ]

    for user_input in test_inputs:
        print(f"\n用户输入: {user_input}")
        result = app.invoke({
            "input": user_input,
            "intent": "",
            "condition": "",
            "train_info": {},
            "city": "",
            "response": "",
            "context": {}
        })
        print(f"回复: {result['response']}")


if __name__ == "__main__":
    main()