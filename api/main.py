
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,Field
from langchain_core.messages import HumanMessage

from graph.graph_impl import graph

app = FastAPI(
    title="Personal Task Manager AI",
    description="AI-powered task management API",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    conversation_id: str = Field(
        min_length=1,
        max_length=100
    )

    message: str = Field(
        min_length=1,
        max_length=5000
    )


class ChatResponse(BaseModel):
    conversation_id: str
    response: str


@app.get("/")
def home():
    return {
        "message": "Personal Task Manager AI API is running"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        config = {
            "configurable": {
                "thread_id": request.conversation_id
            }
        }

        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(content=request.message)
                ]
            },
            config=config
        )

        ai_response = result["messages"][-1].content

        return ChatResponse(
            conversation_id=request.conversation_id,
            response=ai_response
        )
    except Exception as e:

        print(f"Agent execution error: {e}")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your request. Please try again."
        )
