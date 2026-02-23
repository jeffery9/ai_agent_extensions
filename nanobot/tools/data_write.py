# -*- coding: utf-8 -*-
from typing import Any, Dict
from nanobot.agent.tools.base import Tool
import logging

logger = logging.getLogger(__name__)

class OdooCreateTool(Tool):
    """Tool to create a new Odoo record."""
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "create_odoo_record"

    @property
    def description(self) -> str:
        return "Creates a new record in Odoo (e.g., Customer, Task, Note, Lead)."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "Odoo model name (e.g., 'crm.lead', 'project.task')"},
                "vals": {"type": "object", "description": "Dictionary of field values to set (e.g. {'name': 'New Task', 'user_id': 2})"}
            },
            "required": ["model", "vals"]
        }

    async def execute(self, model: str, vals: dict, **kwargs) -> str:
        try:
            res = self.client.mcp_call("create_record", {
                "model": model,
                "vals": vals
            })
            return res.get('content', [{}])[0].get('text', 'Success')
        except Exception as e:
            return f"Error: {str(e)}"

class OdooWriteTool(Tool):
    """Tool to modify an existing Odoo record."""
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "write_odoo_record"

    @property
    def description(self) -> str:
        return "Modifies fields of an existing Odoo record by its ID."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "Odoo model name"},
                "res_id": {"type": "integer", "description": "The Odoo ID of the record"},
                "vals": {"type": "object", "description": "Dictionary of field values to update (e.g. {'description': 'Updated content'})"}
            },
            "required": ["model", "res_id", "vals"]
        }

    async def execute(self, model: str, res_id: int, vals: dict, **kwargs) -> str:
        try:
            res = self.client.mcp_call("write_record", {
                "model": model,
                "res_id": res_id,
                "vals": vals
            })
            return "Successfully updated."
        except Exception as e:
            return f"Error: {str(e)}"
