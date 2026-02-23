# -*- coding: utf-8 -*-
from typing import Any, List, Optional
from nanobot.agent.tools.base import Tool
import logging

logger = logging.getLogger(__name__)

class OdooQueryTool(Tool):
    """Tool to search and retrieve Odoo business data."""
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "search_odoo_records"

    @property
    def description(self) -> str:
        return "Searches Odoo for business records (e.g., Sales Orders, Stock, Customers) based on search terms."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "Odoo model name (e.g., 'sale.order', 'stock.quant')"},
                "domain": {"type": "array", "description": "Odoo search domain (e.g. [['name','ilike','SO001']])"},
                "fields": {"type": "array", "items": {"type": "string"}, "description": "Fields to retrieve"}
            },
            "required": ["model"]
        }

    async def execute(self, model: str, domain: list = None, fields: list = None, **kwargs) -> str:
        try:
            res = self.client.mcp_call("search_records", {
                "model": model,
                "domain": domain or [],
                "fields": fields or ['display_name']
            })
            # Handle MCP response structure: {"content": [{"type": "text", "text": "..."}]}
            content = res.get('content', [{}])[0].get('text', '[]')
            return content
        except Exception as e:
            return f"Search failed: {str(e)}"

class OdooGetRecordTool(Tool):
    """Tool to fetch detail of a specific Odoo record."""
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "get_odoo_record_detail"

    @property
    def description(self) -> str:
        return "Fetches full details of a specific Odoo record by its ID."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "Odoo model name"},
                "res_id": {"type": "integer", "description": "The Odoo ID of the record"},
                "fields": {"type": "array", "items": {"type": "string"}, "description": "Specific fields to fetch"}
            },
            "required": ["model", "res_id"]
        }

    async def execute(self, model: str, res_id: int, fields: list = None, **kwargs) -> str:
        try:
            res = self.client.mcp_call("get_record", {
                "model": model,
                "res_id": res_id,
                "fields": fields
            })
            return res.get('content', [{}])[0].get('text', '{}')
        except Exception as e:
            return f"Fetch failed: {str(e)}"
