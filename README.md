# Price Watch Agent

A small agentic AI project: an LLM-driven agent that watches the price
of a product, judges whether it's a genuine good deal, and sends a
push notification if so.

Built as a learning exercise, following the agentic pattern taught in
Ed Donner's "AI Engineer Core Track" (Udemy) - Scanner, Evaluator,
Notifier, and a tool-calling Planner - but written from scratch, in a
simpler form, and applied to a product I actually wanted to buy: a
MacBook Air.

## Why this is "agentic"

`planner.py` gives an LLM three tools (`check_price`, `evaluate_deal`,
`notify`) and a goal in plain English. The LLM itself decides which
tool to call, in what order, and when it's done - nothing in the code
hard-codes the sequence. That decide → act → observe → decide-again
loop, driven entirely by what the LLM learns from each tool's result,
is what makes this agentic rather than a fixed script.

## Architecture

```
price_watch/
  agents/
    scanner_agent.py     # fetches real shopping data (SerpApi/Google Shopping)
    evaluator_agent.py    # LLM judges: is this price a good deal?
    notifier_agent.py     # sends a Pushover notification
  planner.py               # the tool-calling loop (the orchestrator)
  main.py                  # entry point
```

- **ScannerAgent** searches Google Shopping (via [SerpApi](https://serpapi.com))
  for the product, filters out used/refurbished listings, and uses an
  LLM to pick the cheapest listing that's a genuine, current, one-time
  purchase price - rejecting things like weekly rental pricing,
  financing installments, or the wrong product variant.
- **EvaluatorAgent** judges whether that price is a good deal relative
  to a target price, returning a structured, Pydantic-validated result.
- **NotifierAgent** sends a real push notification via Pushover.
- **PlannerAgent** is the brain: it's handed the three tools above and
  a goal, and decides the sequence itself.

## Setup

1. `pip install openai python-dotenv requests pydantic`
2. Copy `.env.example` to `.env` and fill in:
   - `OPENAI_API_KEY`
   - `SERPAPI_KEY` (free tier at [serpapi.com](https://serpapi.com))
   - `PUSHOVER_USER` / `PUSHOVER_TOKEN` (one-time $5 license at [pushover.net](https://pushover.net))
3. Edit `main.py` to set your product name and target price:
```python
   planner = PlannerAgent(
       product_name="MacBook Air 13-inch M4",
       target_price=1000
   )
```
4. Run it:
```
   python main.py

   Note: target_price is not calculated by the agent — it's simply the maximum price you're personally willing to pay. Set it to whatever number makes sense for you before running the script.

   code snippet from main.py:
   if __name__ == "__main__":
    planner = PlannerAgent("MacBook Air 13-inch M4", target_price=1500)  # target price ->the most you're willing to pay - set this yourself
    planner.run()
```

## Known limitations

This was built as a learning project, not a production tool - a few
honest caveats:

- **Real shopping data is messy.** Along the way, the Scanner had to
  be taught (through actual debugging, not upfront design) to reject:
  weekly rental pricing shown as if it were a purchase price, older
  chip generations mixed into results for the same product name, and
  refurbished/open-box listings that weren't always flagged by the
  data source's structured fields - some only revealed themselves in
  the listing title.
- **The LLM's judgment isn't infallible** - it can still occasionally
  misjudge an unfamiliar or ambiguous listing. There's no guarantee
  every "good deal" notification is actually correct.
- **This is a single-product watcher**, run manually or on a schedule
  you set up yourself - there's no built-in scheduler here.


## What this project demonstrates

- Tool-calling / function-calling with an LLM-driven planning loop
- Structured, validated LLM outputs using Pydantic
- Handling real-world, inconsistent API data through a mix of
  deterministic filtering and LLM judgment
- A genuinely adaptive agent - the same code produces different
  execution paths depending on what it discovers at runtime

## License

This project is licensed under the MIT License.
