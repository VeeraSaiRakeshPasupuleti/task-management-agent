
from langchain_core.messages import HumanMessage
from graph.graph_impl import graph

# One conversation ID for this CLI session
config = {
    "configurable": {
        "thread_id": "task_manager_user_101"
    }
}

print("Personal Task Manager AI Agent")
print("Type 'exit' to stop.\n")

while True:
    user_input = input("You: ").strip()

    if user_input.lower() in ["exit", "quit"]:
        print("Agent: Goodbye!")
        break

    if not user_input:
        continue

    try:
        response = graph.invoke(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config=config
        )

        # Get the latest assistant response
        last_message = response["messages"][-1]
        print(last_message)
        print("\nAgent:", last_message.content, "\n")

    except Exception as error:
        print("\nError:", error, "\n")
