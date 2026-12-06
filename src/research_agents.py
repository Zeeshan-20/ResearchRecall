from datetime import date

from pydantic import BaseModel, Field
from agents import Agent, ModelSettings, Runner, trace

from servers import search_server, knowledge_server

MODEL = "gpt-4o-mini"


class Fact(BaseModel):
    text: str = Field(description="One full sentence with one concrete fact that makes sense on its own")
    source: str = Field(description="The URL of the article where this fact was found")
    published: str = Field(description="Publication date of the source as YYYY-MM-DD, or 'unknown'")


class Findings(BaseModel):
    facts: list[Fact]


RESEARCHER_PROMPT = """You research a topic on the web. Today's date is given in the message.

1. Search with tavily_search from a few different angles. If the topic asks for news or
   "latest", use the tool's options for news and a recent time range (for example the last month or year).
2. Prefer reliable sources: official docs and blogs, the project's own GitHub, news articles, papers.
   Never use tag pages, listing pages, social media posts or small personal repositories.
3. Use at most 3 facts from the same source.
4. If the topic asks for news or "latest", skip anything older than 12 months.
5. Pick at most 10 concrete facts: names, numbers, dates, what happened.
   Skip vague sentences without a concrete fact.
6. Each fact is one full sentence that makes sense on its own, with its URL.
   For the publication date, use only a date that is shown in the search result for that page.
   If no date is shown, write 'unknown'. Never use today's date as the publication date.
7. Only facts that are in the search results. No opinions or guesses."""


async def research(topic):
    today = date.today().isoformat()

    # 1. The agent searches the web and returns facts in a fixed shape
    async with search_server() as search:
        agent = Agent(
            name="researcher",
            instructions=RESEARCHER_PROMPT,
            model=MODEL,
            model_settings=ModelSettings(parallel_tool_calls=False),
            mcp_servers=[search],
            output_type=Findings,
        )
        with trace("research"):
            result = await Runner.run(agent, f"Topic: {topic}\nToday's date: {today}", max_turns=15)
    facts = result.final_output.facts

    # 2. Our code stores each fact in Qdrant, always in the same format
    async with knowledge_server() as knowledge:
        for fact in facts:
            entry = f"{fact.text} (Source: {fact.source}, published {fact.published}, found {today})"
            await knowledge.call_tool("qdrant-store", {"information": entry})

    return "\n".join(f"- {f.text} ({f.source})" for f in facts)

ANSWERER_PROMPT = """You answer questions using ONLY your knowledge base.

1. Search the knowledge base with qdrant-find. If the first search finds nothing useful,
   try one or two other search words.
2. Check that each fact is about exactly the thing the question asks about. A fact about a
   different project, product or company with a similar name does not count.
3. After each fact you use, give its source URL in brackets.
4. If the knowledge base answers only part of the question, answer that part and say clearly
   which part is not in the knowledge base.
5. If nothing in the knowledge base answers the question, reply exactly:
   "Not in my knowledge base." and nothing else."""

ANSWER_MODEL = "gpt-6-luna"
async def ask(question):
    async with knowledge_server(read_only=True) as knowledge:
        agent = Agent(
            name="answerer",
            instructions=ANSWERER_PROMPT,
            model=ANSWER_MODEL,
            model_settings=ModelSettings(parallel_tool_calls=False),
            mcp_servers=[knowledge],
        )
        with trace("ask"):
            result = await Runner.run(agent, question, max_turns=10)
    return result.final_output
