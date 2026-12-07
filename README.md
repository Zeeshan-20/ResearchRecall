# Research and Recall: agentic RAG with MCP servers

Two AI agents share one knowledge base. The researcher searches the web on a topic you give it and stores the facts it finds, each with its source link and date. The answerer can only read that knowledge base. It answers your questions from the stored facts and names the sources, and when the facts don't answer the question it replies "Not in my knowledge base." instead of guessing.

Research tab: the researcher stores facts with their sources.

![Research tab: stored facts with source links](docs/Research.png)

Ask tab: the answerer replies from the stored facts.

![Ask tab: answer with sources](docs/ask.png)

## How it works

```
Research tab: topic
  -> researcher agent searches the web (Tavily MCP server)
  -> returns up to 10 facts in a fixed format (Pydantic: text, source URL, publication date)
  -> plain code stores each fact in a local Qdrant vector database (Qdrant MCP server)

Ask tab: question
  -> answerer agent searches Qdrant (read-only: it can find facts but not store them)
  -> answers only from facts that directly answer the question, with source links
  -> or replies "Not in my knowledge base."
```

The facts stay on disk in `memory/qdrant/`, so you can ask about today's research next week without searching the web again.

The design follows one rule: the model decides what to keep, and plain code decides how it is stored. When the researcher agent called `qdrant-store` itself, it sometimes saved only the source line without the fact, and parallel tool calls failed with an extra argument. Returning the facts in a fixed schema and storing them in code fixed both.

## Tech stack

Python 3.12, OpenAI Agents SDK, Model Context Protocol (MCP), Tavily MCP server (web search), Qdrant MCP server (vector database with local embeddings), Pydantic, Gradio, `uv`.

The researcher uses `gpt-4o-mini` and the answerer `gpt-6-luna`. Both are set at the top of `src/research_agents.py`.

## Setup

You need Python 3.12+, [uv](https://docs.astral.sh/uv/), Node.js (the Tavily server runs with `npx`), an OpenAI API key and a free [Tavily](https://www.tavily.com) API key.

```bash
git clone https://github.com/Zeeshan-20/ResearchRecall.git
cd ResearchRecall
uv sync
cp .env.example .env      # then put your OpenAI and Tavily keys into .env
source .venv/bin/activate
uv run python app.py
```

Open the address that Gradio prints (usually http://127.0.0.1:7860).

The first run is slow: `npx` and `uvx` download the two MCP servers, and Qdrant downloads a small embedding model (about 90 MB). Later runs start faster.

## Usage

1. In the Research tab, type a topic, for example `LangGraph latest news`, and click Research and store. After about a minute the app lists the facts it saved.
2. In the Ask tab, ask a question about that topic, for example `Which companies use LangGraph?`. The answer lists the facts it used and their source links.
3. Ask something the research did not cover, such as `What is the price of Bitcoin today?`. The app should reply `Not in my knowledge base.`

Wait for one button to finish before you press the other. The local Qdrant database can only be opened by one process at a time.

To start over with an empty knowledge base, stop the app and run `rm -rf memory/qdrant`.


## Project structure

```
app.py                  Gradio page with the Research and Ask tabs
src/servers.py          Settings for the Tavily and Qdrant MCP servers, and the tool filters
src/research_agents.py  research(): researcher agent plus storage; ask(): read-only answerer
```

## Limits

- Research results change from run to run, because they depend on live web search and the model. One run on the same topic stored nothing about versions, while an earlier one did.
- One user at a time. The app is meant to run locally.
