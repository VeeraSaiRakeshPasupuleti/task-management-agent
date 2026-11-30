from langchain.tools import tool
from database.db import add_task as db_add_task, get_all_tasks as db_get_all_tasks, update_task as db_update_task, complete_task as db_complete_task, delete_task as db_delete_task, get_pending_tasks as db_get_pending_tasks, search_tasks as db_search_tasks
from typing import Optional


@tool
def add_task(title: str,
    description: Optional[str] = None,
    due_date: Optional[str] = None,
    priority: str = "MEDIUM") -> str:
    """
    Creates a new task in task manager
    title: Name of the task.
    description: Detailed description of the task.
    due_date: Due date in YYYY-MM-DD format.
    priority: LOW, MEDIUM or HIGH.
    """
    result=db_add_task(title, description, due_date, priority)

    return str(result)

@tool
def update_task(task_id:int, 
    title: str,
    description: Optional[str] = None,
    due_date: Optional[str] = None,
    priority: str = "MEDIUM") -> str:
    """
    Update an existing task in task manager.
    title: Name of the task
    description: Detailed description of the task.
    due_date: Due date in YYYY-MM-DD format.
    priority: LOW, MEDIUM or HIGH.
    """
    result=db_update_task(task_id, title, description, due_date, priority)
    return str(result)


@tool
def get_all_tasks():
    """
    Retrieve all tasks from the database.
    Use this tool when the user asks to see all their tasks
    """
    result=db_get_all_tasks()
    if not result:
        return "No tasks found"
    # print("Result: ",result)
    return str(result)

@tool
def get_all_pending_tasks():
    """
    Retrieves all pending tasks available.
    """
    result=db_get_pending_tasks()

    if not result:
        return "No pending tasks found"

    return str(result)

@tool
def complete_task(task_id)-> str:
    """
    Update a task as completed in task manager.
    Args:
    task_id: Id of the task
    """
    result=db_complete_task(task_id)
    return str(result)

@tool
def delete_task(task_id)-> str:
    """
    Delete a task from the task manager.
    Args:
    task_id: Id of the task
    """
    try:
        result=db_delete_task(task_id)
    except Exception as e:
        print("Error: ",e)
    return str(result)

@tool
def search_tasks(keyword: str):
    """
    Search tasks using a keyword from their title.
    Use this before updating a task when the user identifies
    it by title rather than task ID.
    """

    if not keyword or not keyword.strip():
        return "Please provide a task keyword."

    tasks = db_search_tasks(keyword.strip())

    if not tasks:
        return "No matching tasks found."

    return tasks

task_tools=[search_tasks,add_task,get_all_tasks,get_all_pending_tasks,update_task, complete_task,delete_task]