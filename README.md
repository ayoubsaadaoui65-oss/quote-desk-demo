# Quote Desk (demo)

A small AI workflow for freight and trading teams that quote from a rate sheet. It reads a customer's message, checks it against the rates, works out the price and drafts the reply. A person approves every reply before it is logged as sent.

This is a demo with sample rates, not a client system.

## How it works

message -> parse -> validate -> price -> draft -> review -> send

- **parse**: Gemini turns the message into a structured form. It never calculates a price.
- **validate**: plain code checks the form. It catches ports we don't serve, lanes we don't run and container sizes we don't offer first. Only then does it ask for missing details.
- **price**: plain code finds the lane rate, adds the cargo surcharge and multiplies by the number of containers.
- **draft**: a template writes either the quote or a reply that explains or asks.
- **review**: the run pauses so a person can read the form and the draft, edit the text, and approve or stop.
- **send**: approved replies are written to `sent_quotes.csv`.

## What it does in each case

| Request | Result |
|---|---|
| Complete and on a lane we serve | A priced quote |
| A port we don't serve | A reply saying so, listing the ports we do serve |
| A size not offered on that lane | A reply naming the sizes that are offered |
| A detail not stated | A reply asking for it, with no guessing |

## Run it

1. `pip install -r requirements.txt`
2. Create a `.env` file with your Gemini API key (as `GOOGLE_API_KEY`) and `GEMINI_MODEL`
3. In the terminal: `python main.py`
4. Or open it in LangGraph Studio: `langgraph dev`

## Files

- `models.py`: the form the model fills in
- `state.py`: what flows through the graph
- `rates.py`, `rates.csv`, `surcharges.csv`: the sample rate sheet and the lookups
- `nodes.py`: the six steps
- `graph.py`: how the steps connect
- `main.py`: the terminal screen for the person who approves

Built by Ayoub at TactOps (AI Workflow Automation). To talk about a workflow like this in your business, book a 20-minute review: https://cal.com/tactops/workflow-review