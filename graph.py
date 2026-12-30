from langgraph.graph import END, StateGraph, START
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from nodes import draft, parse, price, review, send, validate
from state import QuoteState

builder = StateGraph(QuoteState)

builder.add_node("parse", parse)
builder.add_node("validate", validate)
builder.add_node("get_price", price)
builder.add_node("write_draft", draft)
builder.add_node("review", review)
builder.add_node("send", send)

builder.add_edge(START, "parse")
builder.add_edge("parse", "validate")
builder.add_edge("get_price", "write_draft")
builder.add_edge("write_draft", "review")
builder.add_edge("send", END)

def after_validate(state: QuoteState) -> str:
    return "write_draft" if state["missing"] else "get_price"


def after_review(state: QuoteState) -> str:
    return "send" if state["approved"] else END


builder.add_conditional_edges("validate", after_validate, ["write_draft", "get_price"])
builder.add_conditional_edges("review", after_review, ["send", END])

serde = JsonPlusSerializer(allowed_msgpack_modules=[("models", "QuoteRequest")])
graph = builder.compile(checkpointer=InMemorySaver(serde=serde))
studio_graph = builder.compile()