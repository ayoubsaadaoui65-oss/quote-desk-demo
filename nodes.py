import os
import csv

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from models import QuoteRequest
from datetime import date
from rates import ports_texts
from state import QuoteState
from rates import destinations_from, lane_exists, ports_texts, sizes_on_lane, total_price
from langgraph.types import interrupt

load_dotenv()

llm = ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"])
parser_llm = llm.with_structured_output(QuoteRequest)

SYSTEM_PROMPT = """You turn shipping quote requests into structured data.
Today is {today} ({weekday}).

Ports we serve (use these exact spellings):
{ports}
"""

RULES = """Rules:
- Fill origin and destination only if the place clearly matches a port on the list, using our spelling. Otherwise leave them null. Always copy the customer's own words into origin_text and destination_text.
- Never guess. If something is not stated or unclear, leave it null.
- ready_date is when the cargo can load at the origin. arrive_by is when it must arrive.
- A phrase like "2x40ft" means quantity 2 and container_size 40ft.
- Always copy the customer's own words for the container size into container_size_text.
"""


def parse(state: QuoteState) -> dict:
    today = date.today()
    system = SYSTEM_PROMPT.format(today=today.isoformat(), weekday=today.strftime("%A"), ports=ports_texts()) + RULES
    request = parser_llm.invoke([("system", system), ("human", state["message"])])
    return {"request": request}


def validate(state: QuoteState) -> dict:
    r = state["request"]
    known = ports_texts().split("\n")
    if r.origin not in known:
        r.origin_text = r.origin_text or r.origin
        r.origin = None
    if r.destination not in known:
        r.destination_text = r.destination_text or r.destination
        r.destination = None
    ports = ports_texts().replace("\n", ", ")
    problems = []
    for port, text in [(r.origin, r.origin_text), (r.destination, r.destination_text)]:
        if r.origin and r.destination and not lane_exists(r.origin, r.destination):
            options = ", ".join(destinations_from(r.origin)) or "no destinations yet"
            problems.append(f"We have no standing rate from {r.origin} to {r.destination}. From {r.origin} we serve: {options}.")
        if r.origin and r.destination and r.container_size:
            sizes = sizes_on_lane(r.origin, r.destination)
            if sizes and r.container_size not in sizes:
                problems.append(f"We do not offer {r.container_size} on {r.origin} to {r.destination}. Sizes offered: {', '.join(sizes)}.")
        if r.container_size is None and r.container_size_text is not None:
            problems.append(f"We do not offer {r.container_size_text}. Sizes we offer: 20ft, 40ft, 40ft HC.")
        if port is None and text is not None:
            problems.append(f"We have no standing rate for {text}. Ports we serve: {ports}.")
        if problems:
            return {"missing": problems}
        required = {
        "origin port": r.origin,
        "destination port": r.destination,
        "container size": r.container_size,
        "number of containers": r.quantity,
        "type of goods": r.cargo_type,
    }
    for label, value in required.items():
        if value is None:
            problems.append(f"Please tell us the {label}.")
    return {"missing": problems}


def price(state: QuoteState) -> dict:
    r = state["request"]
    total = total_price(r.origin, r.destination, r.container_size, r.cargo_type, r.quantity)
    return {"price": total}


def draft(state: QuoteState) -> dict:
    if state["missing"]:
        lines = "\n".join(state["missing"])
        return {"draft": f"Thanks for your request.\n\n{lines}\n\nBest regards."}
    r = state["request"]
    quote = f"{r.quantity} x {r.container_size} ({r.cargo_type} cargo) from {r.origin} to {r.destination}"
    return {"draft": f"Thanks for your request.\n\nOur rate for {quote} is USD {state['price']:,.2f}.\n\nBest regards."}


def send(state: QuoteState) -> dict:
    with open("sent_quotes.csv", "a", newline="") as f :
        csv.writer(f).writerow([date.today().isoformat(), state["customer_id"], state.get("price"), state["draft"]])
    return {}


def review(state: QuoteState) -> dict:
    shown = {"request": state["request"].model_dump(), "draft": state["draft"]}
    decision = interrupt(shown)
    return {"draft": decision["draft"], "approved": decision["approved"]}