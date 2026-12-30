from langgraph.types import Command

from graph import graph

message = input("Customer message: ")
config = {"configurable": {"thread_id": "1"}}
result = graph.invoke({"message": message, "customer_id": "C1"}, config)
shown = result["__interrupt__"][0].value
print(shown["request"])
print(shown["draft"])
edited = input("New text, or press Enter to keep the draft: ") or shown["draft"]
answer = input("Send this reply? (y/n): ")
graph.invoke(Command(resume={"draft": edited, "approved": answer == "y"}), config)