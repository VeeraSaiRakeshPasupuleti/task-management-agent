from typing import TypedDict, NotRequired, Literal
from langgraph.graph import MessagesState,add_messages
from typing_extensions import Annotated

class PendingTask(TypedDict, total=False):
    title: str
    description: str | None
    due_date: str | None
    priority: Literal["LOW", "MEDIUM", "HIGH"]


class TaskManagerState(MessagesState):
    pending_task: NotRequired[PendingTask | None]
    awaiting_field: NotRequired[str | None]
    intent: NotRequired[str | None]
    route: NotRequired[str | None]
    pending_delete_id: NotRequired[int | None]

    matching_tasks: NotRequired[list[dict] | None]
    pending_update: NotRequired[dict | None]