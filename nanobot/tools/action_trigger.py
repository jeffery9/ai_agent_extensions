# -*- coding: utf-8 -*-
from typing import Any, Dict, List
from nanobot.agent.tools.base import Tool
import logging
import json

logger = logging.getLogger(__name__)

class ProposeOdooActionTool(Tool):
    """Tool to create a staged AI activity in Odoo for human approval."""
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "propose_odoo_action"

    @property
    def description(self) -> str:
        return "Proposes a business action to be reviewed and approved by a human in Odoo. Use this for sensitive operations like canceling orders, changing prices, etc."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "res_model": {"type": "string", "description": "The Odoo model (e.g., 'sale.order')"},
                "res_id": {"type": "integer", "description": "The record ID"},
                "summary": {"type": "string", "description": "Short summary of the proposed action"},
                "action_type": {"type": "string", "description": "Type of action (currently only 'odoo_orm')"},
                "method": {"type": "string", "description": "The Odoo method to call upon approval (e.g., 'action_cancel')"},
                "args": {"type": "array", "description": "Positional arguments for the method"},
                "kwargs": {"type": "object", "description": "Keyword arguments for the method"}
            },
            "required": ["res_model", "res_id", "summary", "method"]
        }

    async def execute(self, res_model: str, res_id: int, summary: str, method: str, args: list = None, kwargs: dict = None, **extra) -> str:
        proposed_action = {
            "action_type": "odoo_orm",
            "description": summary,
            "model": res_model,
            "method": method,
            "res_id": res_id,
            "args": args or [],
            "kwargs": kwargs or {}
        }
        try:
            res = self.client.mcp_call("create_activity", {
                "res_model": res_model,
                "res_id": res_id,
                "summary": summary,
                "proposed_action": proposed_action
            })
            return res.get('content', [{}])[0].get('text', 'Proposed')
        except Exception as e:
            return f"Error: {str(e)}"

class CallOdooMethodTool(Tool):
    """Tool to call an Odoo method directly without approval (for safe operations)."""
    def __init__(self, client):
        self.client = client

    @property
    def name(self) -> str:
        return "call_odoo_method"

    @property
    def description(self) -> str:
        return "Calls an Odoo method directly. Only use this for non-destructive, safe operations as per your skill instructions."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "model": {"type": "string", "description": "The Odoo model"},
                "method": {"type": "string", "description": "The method name"},
                "res_id": {"type": "integer", "description": "Record ID (optional)"},
                "args": {"type": "array", "description": "Positional arguments"},
                "kwargs": {"type": "object", "description": "Keyword arguments"}
            },
            "required": ["model", "method"]
        }

    async def execute(self, model: str, method: str, res_id: int = None, args: list = None, kwargs: dict = None, **extra) -> str:
        try:
            res = self.client.mcp_call("call_method", {
                "model": model,
                "method": method,
                "res_id": res_id,
                "args": args or [],
                "kwargs": kwargs or {}
            })
            return res.get('content', [{}])[0].get('text', 'OK')
        except Exception as e:
            return f"Error: {str(e)}"
