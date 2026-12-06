import os
from pathlib import Path

from dotenv import load_dotenv
from agents.mcp import MCPServerStdio, create_static_tool_filter

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=True)

# Web search (Tavily), started with npx
TAVILY_PARAMS = {
    "command": "npx",
    "args": ["-y", "tavily-mcp@latest"],
    "env": {"TAVILY_API_KEY": os.getenv("TAVILY_API_KEY")},
}

# Knowledge base (Qdrant), started with uvx, saved on disk in memory/qdrant
QDRANT_PARAMS = {
    "command": "uvx",
    "args": ["mcp-server-qdrant"],
    "env": {
        "QDRANT_LOCAL_PATH": str(ROOT / "memory" / "qdrant"),
        "COLLECTION_NAME": "knowledge",
    },
}

# Tavily offers several tools; we only allow plain search
SEARCH_ONLY = create_static_tool_filter(allowed_tool_names=["tavily_search"])


def search_server():
    return MCPServerStdio(params=TAVILY_PARAMS, client_session_timeout_seconds=60, tool_filter=SEARCH_ONLY)


# The answerer may only search the knowledge base, not write to it
READ_ONLY = create_static_tool_filter(allowed_tool_names=["qdrant-find"])


def knowledge_server(read_only=False):
    tool_filter = READ_ONLY if read_only else None
    return MCPServerStdio(params=QDRANT_PARAMS, client_session_timeout_seconds=120, tool_filter=tool_filter)


# allowed_tool_names=["tavily_search", "tavily_extract"]