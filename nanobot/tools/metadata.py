# -*- coding: utf-8 -*-
from typing import Any
from nanobot.agent.tools.base import Tool
import logging

logger = logging.getLogger(__name__)

class OdooModelInfoTool(Tool):
    """
    Standard nanobot tool to inspect Odoo model metadata.
    Helps AI understand required fields and data types.
    """
    
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "get_odoo_model_metadata"

    @property
    def description(self) -> str:
        return "Fetches fields, types, and 'required' status for an Odoo model. Use this before creating or writing records to avoid missing fields."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "model": {
                    "type": "string",
                    "description": "The Odoo model technical name (e.g. 'sale.order', 'crm.lead')."
                }
            },
            "required": ["model"]
        }

    async def execute(self, model: str, **kwargs: Any) -> str:
        try:
            res = self.client.mcp_call("get_model_metadata", {"model": model})
            return res.get('content', [{}])[0].get('text', 'No metadata')
        except Exception as e:
            return f"Failed to retrieve metadata: {str(e)}"
