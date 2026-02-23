# -*- coding: utf-8 -*-
from typing import Any
from nanobot.agent.tools.base import Tool
from ai_agent_extensions.common.odoo_client import OdooClient
from ai_agent_extensions.common.base import Action
import logging

logger = logging.getLogger(__name__)

class ExecuteStagedActionTool(Tool):
    """
    Standard nanobot tool to execute a pre-approved Odoo activity.
    """
    
    def __init__(self, odoo_config: dict):
        self.client = OdooClient(
            url=odoo_config['url'],
            db=odoo_config['db'],
            login=odoo_config['login'],
            password=odoo_config['password']
        )

    @property
    def name(self) -> str:
        return "execute_odoo_staged_action"

    @property
    def description(self) -> str:
        return "Executes a business action in Odoo that has been previously staged and approved by a human."

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "activity_id": {
                    "type": "integer",
                    "description": "The ID of the Odoo mail.activity that contains the approved action."
                }
            },
            "required": ["activity_id"]
        }

    async def execute(self, activity_id: int, **kwargs: Any) -> str:
        try:
            # 1. Fetch activity
            act_info = self.client.call("/chatbot_ai_agent/mcp/get_activity", {"activity_id": activity_id})
            
            if act_info.get('ai_status') != 'approved':
                return f"Error: Activity {activity_id} is not in 'approved' state."

            # 2. Deserialize and Execute
            action_dict = act_info.get('proposed_action')
            action = Action.from_dict(action_dict)
            
            logger.info(f"Executing approved action: {action.description}")
            result = await action.execute(self.client) # Note: Action.execute should be async
            
            # 3. Callback to Odoo
            self.client.call("/chatbot_ai_agent/mcp/execute_callback", {
                "activity_id": activity_id,
                "result": result,
                "success": True
            })
            
            return f"Action successfully executed. Result: {result}"
        except Exception as e:
            logger.error(f"Tool execution failed: {str(e)}")
            return f"Execution failed: {str(e)}"
