# -*- coding: utf-8 -*-
import asyncio
import logging
import json
import os
from typing import Any

from ai_agent_extensions.nanobot.tools.execute_staged_action import ExecuteStagedActionTool
from ai_agent_extensions.nanobot.tools.data_query import OdooQueryTool, OdooGetRecordTool
from ai_agent_extensions.nanobot.tools.data_write import OdooCreateTool, OdooWriteTool
from ai_agent_extensions.nanobot.tools.action_trigger import ProposeOdooActionTool, CallOdooMethodTool
from ai_agent_extensions.nanobot.tools.metadata import OdooModelInfoTool
from ai_agent_extensions.nanobot.tools.kb_search import OdooKbSearchTool
from ai_agent_extensions.nanobot.channels.odoo_webhook import OdooWebhookChannel

logger = logging.getLogger("nanobot.extensions.odoo")

def load_odoo_config():
    """Helper to load Odoo credentials from nanobot's config file."""
    config_path = os.path.expanduser("~/.nanobot/config.json")
    if not os.path.exists(config_path):
        logger.error(f"Config file not found at {config_path}. Run init-from-odoo first.")
        return None
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    return config.get('odoo_connection')

class OdooExtension:
    """
    Main Odoo Extension for nanobot.
    Registers tools and manages the webhook listener.
    """
    def __init__(self, agent_loop: Any):
        self.agent = agent_loop
        self.config = load_odoo_config()
        self.webhook_task = None

    async def setup(self):
        """
        Setup phase: 
        1. Register native Python tools.
        2. Start background Webhook Channel.
        """
        if not self.config:
            logger.warning("Odoo extension skipped: No Odoo configuration found.")
            return

        # 1. Register Tools
        execution_tool = ExecuteStagedActionTool(self.config)
        self.agent.tools.register(execution_tool)
        
        query_tool = OdooQueryTool(execution_tool.client)
        get_tool = OdooGetRecordTool(execution_tool.client)
        self.agent.tools.register(query_tool)
        self.agent.tools.register(get_tool)

        create_tool = OdooCreateTool(execution_tool.client)
        write_tool = OdooWriteTool(execution_tool.client)
        self.agent.tools.register(create_tool)
        self.agent.tools.register(write_tool)

        propose_tool = ProposeOdooActionTool(execution_tool.client)
        call_method_tool = CallOdooMethodTool(execution_tool.client)
        self.agent.tools.register(propose_tool)
        self.agent.tools.register(call_method_tool)

        metadata_tool = OdooModelInfoTool(execution_tool.client)
        self.agent.tools.register(metadata_tool)
        
        # RAG Search tool (Integrated with chatbot_ai_kb)
        kb_tool = OdooKbSearchTool(execution_tool.client)
        self.agent.tools.register(kb_tool)
        
        logger.info("Odoo Tools (including RAG) registered successfully.")

        # 2. Start the Webhook Channel
        webhook_config = self.config.get('channels', {}).get('odoo_webhook', {
            'enabled': True,
            'webhook_port': 8000,
            'webhook_secret': self.config.get('webhook_secret')
        })
        
        if webhook_config.get('enabled'):
            webhook_channel = OdooWebhookChannel(webhook_config, self.agent.bus)
            # Standard Channel initialization via start()
            self.webhook_task = asyncio.create_task(webhook_channel.start())
            logger.info("Odoo Webhook Channel started via extension hook.")

    async def shutdown(self):
        """Cleanup on nanobot shutdown."""
        if self.webhook_task:
            self.webhook_task.cancel()
            logger.info("Odoo Webhook Channel shut down.")

# Factory function
async def setup_extension(agent_loop: Any):
    ext = OdooExtension(agent_loop)
    await ext.setup()
    agent_loop.odoo_ext = ext
