"""
Simple web search via DuckDuckGo

Returns clean text snippets the LLM can ground an answer in. 
Used by the websearch agent for questions about the show itself

"""

from __future__ import annotations

from ddgs import DDGS


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Search the web, returns a list of {title, snipper, url}"""
    results: list[dict] = []
    with DDGS() as ddgs: 
        for r in ddgs.text(query, max_results=max_results):
            results.append({
                "title": r.get("title", ""),
                "snippet": r.get("body", ""),
                "url": r.get("href", ""),
            })
    return results