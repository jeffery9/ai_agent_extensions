# -*- coding: utf-8 -*-
from typing import Any
from nanobot.agent.tools.base import Tool
import logging

logger = logging.getLogger(__name__)

class OdooKbSearchTool(Tool):
    """
    Standard tool to perform RAG search in Odoo's Knowledge Base.
    Integrates with the 'chatbot_ai_kb' module.
    """
    
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "search_knowledge_base"

    @property
    def description(self) -> str:
        return "Searches Odoo's internal Knowledge Base (PDFs, docs, wiki) for semantic matches. Use this to find answers about company policies, product specs, or manual instructions."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query or question to look up in the KB."
                },
                "limit": {
                    "type": "integer",
                    "description": "Number of relevant text chunks to retrieve.",
                    "default": 5
                }
            },
            "required": ["query"]
        }

    async def execute(self, query: str, limit: int = 5, **kwargs: Any) -> str:
        try:
            res = self.client.mcp_call("search_kb", {
                "query": query,
                "limit": limit
            })
            return res.get('content', [{}])[0].get('text', 'No relevant information found.')
        except Exception as e:
            return f"Error during KB search: {str(e)}"
