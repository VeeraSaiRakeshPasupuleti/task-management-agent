from langgraph.graph import StateGraph, START, END
from graph.graph_state import TaskManagerState
from langchain_groq import ChatGroq
from agents.tools import task_tools, add_task
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition
import os
from dotenv import load_dotenv
from agents.text_extractor import task_extractor
from agents.prompts import TASK_MANAGER_SYSTEM_PROMPT

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

load_dotenv()
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL"),
    temperature=0
)

llm_with_tools = llm.bind_tools(task_tools)

def route_after_intake(state: TaskManagerState):
    if state.get("route") == "agent":
        return "agent"

    return END

def task_intake_node(state: TaskManagerState):

    messages = state["messages"]

    # Get the latest user message
    latest_user_message = next(
        message.content
        for message in reversed(messages)
        if isinstance(message, HumanMessage)
    )

    # Check whether a task is already being collected
    pending_task = state.get("pending_task") or {}
    pending_intent = state.get("intent")

    # Handle cancellation of an incomplete task
    if pending_intent == "add_task" and latest_user_message.strip().lower() in [
        "cancel",
        "cancel task",
        "never mind",
        "nevermind"
    ]:
        return {
            "pending_task": None,
            "awaiting_field": None,
            "intent": None,
            "route": "end",
            "messages": [
                AIMessage(content="Task creation cancelled.")
            ]
        }

    
    # --------------------------------------------------
    # FIX: Handle the field we are explicitly waiting for
    # --------------------------------------------------

    if (
        pending_intent == "add_task"
        and state.get("awaiting_field") == "title"
    ):

        # The user is responding to our title question.
        # Treat their response directly as the task title.

        task_title = latest_user_message.strip()

        if not task_title:
            return {
                "pending_task": pending_task,
                "awaiting_field": "title",
                "intent": "add_task",
                "route": "end",
                "messages": [
                    AIMessage(
                        content="Please provide a valid task title."
                    )
                ]
            }

        updated_task = dict(pending_task)
        updated_task["title"] = task_title

        # Apply defaults
        updated_task.setdefault("description", None)
        updated_task.setdefault("due_date", None)
        updated_task.setdefault("priority", "MEDIUM")

        # Create the task
        result = add_task.invoke(updated_task)

        return {
            "pending_task": None,
            "awaiting_field": None,
            "intent": None,
            "route": "end",
            "messages": [
                AIMessage(content=str(result))
            ]
        }

    # Give the extractor conversation context and existing task details
    extraction_prompt = f"""
    Extract the user's task creation information.

    Existing pending task details:
    {pending_task}

    Is there already a pending task?
    {pending_intent == "add_task"}

    Latest user message:
    {latest_user_message}

    Instructions:
    - If a task is pending, interpret the latest message as a continuation
      of that task unless the user cancels or clearly changes intent.
    - If the user wants to add a task, set action to add_task.
    - Extract only details explicitly provided by the user or already
      present in the pending task.
    - Do not invent a title, description, deadline, or priority.
    - Convert dates to YYYY-MM-DD where possible.
    - Priority must be LOW, MEDIUM, or HIGH.
    - If the user wants to do something unrelated, set action to other.
    """

    extracted = task_extractor.invoke([
        SystemMessage(
            content="You extract structured task information accurately."
        ),
        HumanMessage(content=extraction_prompt)
    ])

    # If the request is unrelated to task creation,
    # let the normal agent handle it.
    print("Extracted: ",extracted)
    if extracted.action == "other":
        return {"route": "agent"}

    # Handle cancellation
    if extracted.action == "cancel":
        return {
            "pending_task": None,
            "awaiting_field": None,
            "intent": None,
            "route": "end",
            "messages": [
                AIMessage(content="Task creation cancelled.")
            ]
        }

    # --------------------------------------------------
    # 3. Merge previously collected and newly extracted data
    # --------------------------------------------------

    updated_task = dict(pending_task)
    print("Updated Task: ",updated_task)
    if extracted.title is not None:
        updated_task["title"] = extracted.title

    if extracted.description is not None:
        updated_task["description"] = extracted.description

    if extracted.due_date is not None:
        updated_task["due_date"] = extracted.due_date

    if extracted.priority is not None:
        updated_task["priority"] = extracted.priority

    # --------------------------------------------------
    # 4. Check mandatory fields
    # --------------------------------------------------

    if not updated_task.get("title"):
        return {
            "pending_task": updated_task,
            "awaiting_field": "title",
            "intent": "add_task",
            "route": "end",
            "messages": [
                AIMessage(
                    content="What task would you like me to create?"
                )
            ]
        }

    # --------------------------------------------------
    # 5. Apply defaults
    # --------------------------------------------------

    updated_task.setdefault("description", None)
    updated_task.setdefault("due_date", None)
    updated_task.setdefault("priority", "MEDIUM")

    # --------------------------------------------------
    # 6. Create task using the existing LangChain tool
    # --------------------------------------------------

    result = add_task.invoke(updated_task)

    return {
        "pending_task": None,
        "awaiting_field": None,
        "intent": None,
        "route": "end",
        "messages": [
            AIMessage(content=str(result))
        ]
    }

def delete_confirmation_node(state: TaskManagerState):

    messages = state["messages"]

    latest_message = next(
        message.content
        for message in reversed(messages)
        if isinstance(message, HumanMessage)
    )

    pending_delete_id = state.get("pending_delete_id")

    if pending_delete_id is None:
        return {
            "route": "agent"
        }

    response = latest_message.strip().lower()

    # User confirms deletion
    if response in ["yes", "yes please", "confirm", "delete it"]:

        result = delete_task.invoke({
            "task_id": pending_delete_id
        })

        return {
            "pending_delete_id": None,
            "route": "end",
            "messages": [
                AIMessage(content=str(result))
            ]
        }

    # User rejects deletion
    elif response in ["no", "nope", "cancel", "don't delete"]:

        return {
            "pending_delete_id": None,
            "route": "end",
            "messages": [
                AIMessage(content="Deletion cancelled. Your task has not been deleted.")
            ]
        }

    # User provides an unclear response
    return {
        "route": "end",
        "messages": [
            AIMessage(content="Please confirm with 'Yes' to delete the task or 'No' to cancel.")
        ]
    }


def agent_node(state: TaskManagerState):

    messages = [
        SystemMessage(content=TASK_MANAGER_SYSTEM_PROMPT)
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


# def build_agent(state: TaskManagerState):
#     system_prompt="""
#         You are a Personal Task Manager AI Assistant.

#         You help users manage their tasks using the available tools.

#         Available operations:
#         - Add tasks
#         - View all tasks
#         - View pending tasks
#         - Update tasks
#         - Delete tasks
#         - Complete tasks

#         Rules:

#         1. A task title is mandatory.
#         2. Description is optional.
#         3. Due date is optional. If not provided, use None.
#         4. Priority is optional. If not provided, use MEDIUM.
#         5. If the title is missing, ask the user for it.
#         6. Do not invent task details.
#         7. If the user explicitly says they want to provide a deadline or
#         priority but hasn't supplied it, ask for the missing value.
#         8. Remember relevant details from previous messages.
#         9. Use the appropriate tool for database operations.
#         10. Do not claim an operation succeeded until the tool confirms it.
#         11. Do not create duplicate tasks.
#         12. Before deleting a task, ask the user for confirmation.
#         13. Keep responses clear and concise.
#         """
#     llm=ChatGroq(model=os.getenv("GROQ_MODEL"),
#     temperature=0)

#     llm_with_tools=llm.bind_tools(task_tools)

#     return {"messages":llm_with_tools.invoke([system_prompt]+state['messages'])}


def task_selection_node(state: TaskManagerState):

    messages = state["messages"]

    latest_message = next(
        message.content
        for message in reversed(messages)
        if isinstance(message, HumanMessage)
    )

    matching_tasks = state.get("matching_tasks") or []

    selected_task = next(
        (
            task for task in matching_tasks
            if str(task["id"]) == latest_message.strip()
        ),
        None
    )

    if selected_task:

        pending_update = state.get("pending_update") or {}

        result = update_task.invoke({
            "task_id": selected_task["id"],
            **pending_update
        })

        return {
            "matching_tasks": None,
            "pending_update": None,
            "route": "end",
            "messages": [
                AIMessage(content=str(result))
            ]
        }

    return {
        "route": "end",
        "messages": [
            AIMessage(
                content="Please select a valid task ID from the matching results."
            )
        ]
    }
def route_after_confirmation(state: TaskManagerState):
    if state.get("route") == "agent":
        return "task_intake"

    return END
workflow=StateGraph(TaskManagerState)

workflow.add_node("delete_confirmation", delete_confirmation_node)
workflow.add_node("task_intake", task_intake_node)
workflow.add_node("agent",agent_node)
workflow.add_node("tools",ToolNode(task_tools))
workflow.add_node("task_selection", task_selection_node)

workflow.add_conditional_edges(
    START,
    lambda state: (
        "delete_confirmation"
        if state.get("pending_delete_id") is not None
        else "task_selection"
        if state.get("matching_tasks")
        else "task_intake"
    ),
    {
        "delete_confirmation": "delete_confirmation",
        "task_selection": "task_selection",
        "task_intake": "task_intake"
    }
)
workflow.add_edge("task_selection", END)

workflow.add_conditional_edges(
"delete_confirmation",
route_after_confirmation,
{
    "task_intake": "task_intake",
    END: END
}
)
workflow.add_conditional_edges(
    "task_intake",
    route_after_intake,
    {
        "agent": "agent",
        END: END
    }
)
workflow.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        END: END
    }
)
workflow.add_edge("tools", "agent")

graph=workflow.compile(
    checkpointer=InMemorySaver()
)
