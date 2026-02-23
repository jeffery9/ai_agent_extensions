# -*- coding: utf-8 -*-
from abc import ABC, abstractmethod
from typing import Any, Dict
import json
import logging

logger = logging.getLogger(__name__)

class Action(ABC):
    """Base class for serializable AI Agent actions."""
    def __init__(self, action_type: str, description: str, params: Dict[str, Any]):
        self.action_type = action_type
        self.description = description
        self.params = params

    @abstractmethod
    async def execute(self, client: Any) -> str:
        """Execute the action via OdooClient."""
        pass

    def to_json(self) -> str:
        return json.dumps({
            "action_type": self.action_type,
            "description": self.description,
            "params": self.params
        })

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Action":
        if data["action_type"] == "odoo_orm":
            return OdooORMAction(**data)
        raise ValueError(f"Unknown action_type: {data['action_type']}")

class OdooORMAction(Action):
    """Action that performs Odoo ORM operations (e.g., write, button call)."""
    def __init__(self, description: str, model: str, method: str, res_id: int = None, args: list = None, kwargs: dict = None, **extra):
        params = {
            "model": model,
            "method": method,
            "res_id": res_id,
            "args": args or [],
            "kwargs": kwargs or {}
        }
        super().__init__("odoo_orm", description, params)
        self.model = model
        self.method = method
        self.res_id = res_id
        self.args = args or []
        self.kwargs = kwargs or {}

    async def execute(self, client: Any) -> str:
        """Call Odoo's generic dataset/call_kw controller or a custom one."""
        # Note: In a real nanobot integration, we'd use JSON-RPC call to Odoo
        logger.info(f"Executing AI Action: {self.description}")
        result = client.call("/web/dataset/call_kw", {
            "model": self.model,
            "method": self.method,
            "args": [self.res_id] + self.args if self.res_id else self.args,
            "kwargs": self.kwargs
        })
        return str(result)
