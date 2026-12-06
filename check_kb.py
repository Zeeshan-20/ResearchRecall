import asyncio
import sys
sys.path.insert(0, "src")
from servers import knowledge_server


async def main():
    async with knowledge_server() as server:
        result = await server.call_tool("qdrant-find", {"query": "LangGraph"})
        for item in result.content:
            print(item.text)
            print("---")

asyncio.run(main())
