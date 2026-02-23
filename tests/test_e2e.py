# -*- coding: utf-8 -*-
import asyncio
import json
import requests
import unittest
from unittest.mock import MagicMock, AsyncMock

# Import our components
from ai_agent_extensions.nanobot.channels.odoo_webhook import OdooWebhookChannel
from ai_agent_extensions.nanobot.tools.data_query import OdooGetRecordTool
from ai_agent_extensions.nanobot.tools.action_trigger import CallOdooMethodTool

class TestOdooAgentE2E(unittest.IsolatedAsyncioTestCase):
    """
    End-to-End Test for Odoo-Nanobot Integration.
    Mocks the nanobot bus and Odoo server to verify logic flow.
    """

    async def asyncSetUp(self):
        # 1. Mock the Message Bus
        self.mock_bus = MagicMock()
        self.mock_bus.publish_inbound = AsyncMock()

        # 2. Setup Channel
        self.config = {
            'webhook_port': 8001,
            'webhook_secret': 'test_secret'
        }
        self.channel = OdooWebhookChannel(self.config, self.mock_bus)
        
        # 3. Start the Webhook Server in background
        await self.channel.start()
        # Give it a moment to start
        await asyncio.sleep(0.5)

    async def asyncTearDown(self):
        await self.channel.stop()

    async def test_webhook_reception_and_bus_publishing(self):
        """Verify that Odoo messages are correctly published to the nanobot bus."""
        webhook_url = "http://127.0.0.1:8001/webhook/odoo/approve"
        payload = {
            "event": "message",
            "content": "Check stock for product 1",
            "channel_id": 123,
            "sender_name": "Jeffery"
        }
        headers = {"X-Nanobot-Secret": "test_secret"}

        # Simulate Odoo POST
        response = requests.post(webhook_url, json=payload, headers=headers)
        self.assertEqual(response.status_code, 200)

        # Verify bus publication
        self.mock_bus.publish_inbound.assert_called_once()
        inbound_msg = self.mock_bus.publish_inbound.call_args[0][0]
        self.assertEqual(inbound_msg.content, "Check stock for product 1")
        self.assertEqual(inbound_msg.sender_id, "Jeffery")

    async def test_tool_logic_flow(self):
        """Verify the Odoo tools can be initialized and would call the right endpoints."""
        # Mock Odoo Client
        mock_client = MagicMock()
        mock_client.call.return_value = {"status": "success", "data": {"qty_available": 50}}

        # 1. Test Query Tool
        get_tool = OdooGetRecordTool(mock_client)
        result = await get_tool.execute(model="product.product", res_id=1, fields=["qty_available"])
        
        # Verify result format
        self.assertIn("50", result)
        mock_client.call.assert_called_with("/chatbot_ai_agent/mcp/get_record", {
            "model": "product.product",
            "res_id": 1,
            "fields": ["qty_available"]
        })

        # 2. Test Action Tool
        mock_client.call.return_value = {"status": "success", "result": "Message Posted"}
        call_tool = CallOdooMethodTool(mock_client)
        result = await call_tool.execute(model="product.product", method="message_post", res_id=1, kwargs={"body": "AI checked stock"})
        
        self.assertIn("Message Posted", result)

if __name__ == '__main__':
    unittest.main()
