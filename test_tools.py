from langchain_groq import ChatGroq
from agents.tools import task_tools
import os
from dotenv import load_dotenv

load_dotenv()
llm=ChatGroq(model=os.getenv("GROQ_MODEL"),temperature=0)

llm_with_tools=llm.bind_tools(task_tools)

response=llm_with_tools.invoke("Show me all tasks")
print("Response: ",response)

print("Selected Tool calls:")
for tool_call in response.tool_calls:
    print("Tool Name:", tool_call["name"])
    print("Arguments:", tool_call["args"])
    selected_tool = next(
        tool for tool in task_tools
        if tool.name == tool_call["name"]
    )

    # Execute the tool
    result = selected_tool.invoke(tool_call["args"])

    print("Tool Result:", result)
