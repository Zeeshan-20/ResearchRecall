import asyncio
import sys
sys.path.insert(0, "src")
from research_agents import ask

QUESTIONS = [
    "What is the latest version of LangGraph and what did it change?",
    "Which companies use LangGraph?",
    "What is the price of Bitcoin today?",
]


async def main():
    for question in QUESTIONS:
        print("Q:", question)
        print("A:", await ask(question))
        print("=" * 40)

asyncio.run(main())
