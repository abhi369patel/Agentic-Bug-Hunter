import asyncio
from typing import List, Dict, Any

# FastMCP provides an MCP client
from fastmcp import Client

MCP_SSE_URL = "http://127.0.0.1:8003/sse"


async def _search_documents_async(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    async with Client(MCP_SSE_URL) as client:
        result = await client.call_tool("search_documents", {"query": query})

        # result is usually a list[dict]
        if isinstance(result, list):
            return result[:top_k]

        return []


def search_documents(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Sync wrapper so your main.py can call normally.
    """
    try:
        return asyncio.run(_search_documents_async(query=query, top_k=top_k))
    except RuntimeError:
        # If already running event loop (rare), fallback
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(_search_documents_async(query=query, top_k=top_k))
