
from typing import Optional, Literal

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os


load_dotenv()


class TaskExtraction(BaseModel):
    action: Literal["add_task", "other", "cancel"] = Field(
        description="Whether the user wants to add a task, do something else, or cancel a pending task."
    )

    title: Optional[str] = Field(
        default=None,
        description="The task title, if provided."
    )

    description: Optional[str] = Field(
        default=None,
        description="Task description, if provided."
    )

    due_date: Optional[str] = Field(
        default=None,
        description="Deadline in YYYY-MM-DD format, if provided."
    )

    priority: Optional[Literal["LOW", "MEDIUM", "HIGH"]] = Field(
        default=None,
        description="Task priority, if provided."
    )


llm = ChatGroq(
    model=os.getenv("GROQ_MODEL"),
    temperature=0
)
try:
    task_extractor = llm.with_structured_output(TaskExtraction)
except Exception as e:
    print("Error: ",e)
