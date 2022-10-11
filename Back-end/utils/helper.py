from agents.agentstate import State
from models.agents import CompleteOrEscalate, ToAppointmentBookingAssistant
from langgraph.prebuilt import tools_condition, ToolNode
from langgraph.graph import END
from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableLambda
from typing import Callable, Literal

class RouteUpdater:
    def __init__(self, tools, update_tool):
        self.tools = tools
        self.update_tool = update_tool

    def route_update_info(self, state: State):
        route = tools_condition(state)
        if route == END:
            return END
        tool_calls = state["messages"][-1].tool_calls
        did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
        if did_cancel:
            return "leave_skill"
        safe_toolnames = [t.name for t in self.tools]
        if all(tc["name"] in safe_toolnames for tc in tool_calls):
            return self.update_tool

def create_entry_node(assistant_name: str, new_dialog_state: str) -> Callable:
    def entry_node(state: State) -> dict:
        tool_call_id = state["messages"][-1].tool_calls[0]["id"]
        return {
            "messages": [ToolMessage(content=f"The assistant is now the {assistant_name}.", tool_call_id=tool_call_id)],
            "dialog_state": new_dialog_state,
        }
    return entry_node

def handle_tool_error(state) -> dict:
    error = state.get("error")
    tool_calls = state["messages"][-1].tool_calls
    return {"messages": [ToolMessage(content=f"Error: {repr(error)}\n please fix your mistakes.", tool_call_id=tc["id"]) for tc in tool_calls]}

def create_tool_node_with_fallback(tools: list) -> dict:
    return ToolNode(tools).with_fallbacks([RunnableLambda(handle_tool_error)], exception_key="error")

def pop_dialog_state(state: State) -> dict:
    messages = []
    if state["messages"][-1].tool_calls:
        messages.append(ToolMessage(content="Resuming dialog with the host assistant.", tool_call_id=state["messages"][-1].tool_calls[0]["id"]))
    return {"dialog_state": "pop", "messages": messages}

def route_to_workflow(state: State) -> Literal["primary_assistant", "appointment_info", "get_info"]:
    dialog_state = state.get("dialog_state")
    if not dialog_state:
        return "primary_assistant"
    return dialog_state[-1]

def route_primary_assistant(state: State):
    route = tools_condition(state)
    if route == END:
        return END
    tool_calls = state["messages"][-1].tool_calls
    if tool_calls:
        if tool_calls[0]["name"] == ToAppointmentBookingAssistant.__name__:
            return "enter_appointment_info"
        return "enter_get_info"
    raise ValueError("Invalid route")
