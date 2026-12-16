# Recorded browser session to replayable API workflow

**An independent proof of concept for Zatanna, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Zatanna. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Zatanna turns websites that have no public API into reliable integrations by working from the site's own internal requests.

## The problem I think you face

Recording a browser session gives you the requests, but replaying them fails the next day: the CSRF token, session id and the account id returned by an earlier call are all different. Someone has to work out by hand which value in each request came from which earlier response, and which values the user typed, before the flow becomes a reusable API.

## What this proof of concept does

- Reads a HAR file and drops static assets such as scripts, styles and images.
- Indexes every value in every response (JSON body paths and headers) in the order they appeared.
- For each request value in query, headers or JSON body, finds the earlier response it came from, or marks it as a user input.
- Outputs an ordered workflow with each parameter's source and the steps it depends on, ready to turn into an API endpoint.

## How it works

```mermaid
flowchart TD
    H[Recorded HAR] --> F[Drop static assets]
    F --> E[For each request in order]
    E --> V[Extract query, header and JSON body values]
    V --> U{Value typed by the user?}
    U -->|yes| I[Parameter: input.name]
    U -->|no| S{Seen in an earlier response?}
    S -->|yes| D[Parameter: stepN.json.path]
    S -->|no| K[Keep as constant]
    I --> W[Workflow step + dependencies]
    D --> W
    K --> W
    W --> R[Index this step's response values]
    R --> E
```

## Architecture

```mermaid
flowchart LR
    BR[Browser recording] --> HAR[(HAR file)]
    HAR --> B[har2api.build]
    IN[User input names] --> B
    B --> WF[Workflow spec]
    WF --> RUN[Replayer / generated API endpoint]
    RUN --> SITE[Target website]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
1. GET  /api/session
2. GET  /api/accounts  (needs step 1)
      query.owner            <- step1.$.user.id
3. POST /api/quotes  (needs step 1, 2)
      header.X-CSRF-Token    <- step1.$.csrf
      body.account           <- step2.$.accounts[0].id
      body.from_zip          <- input.from_zip
      body.to_zip            <- input.to_zip
      body.weight_lb         <- input.weight_lb
4. POST /api/shipments  (needs step 1, 2, 3)
      header.X-CSRF-Token    <- step1.$.csrf
      body.quote             <- step3.$.quote_id
      body.account           <- step2.$.accounts[0].id
      body.reference         <- input.reference
```

## What's in the repo

| File | What it does |
|---|---|
| `har2api.py` | HAR parsing, value tracing and workflow builder |
| `data/make_har.py` | Writes a mock carrier-portal HAR |
| `data/session.har` | The mock HAR |
| `demo.py` | Builds and prints the workflow |
| `tests/` | Tests for token tracing, inputs and dependencies |

## What I inferred, and the limits

I inferred this from Zatanna's public description of building integrations for sites without APIs. The HAR is invented; real sessions also need cookies, form-encoded bodies and values that are transformed between steps, which this POC doesn't cover.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
