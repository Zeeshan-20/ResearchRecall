import asyncio
import sys
sys.path.insert(0, "src")
from research_agents import research

print(asyncio.run(research("LangGraph latest news")))
