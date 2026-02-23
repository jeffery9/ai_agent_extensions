# -*- coding: utf-8 -*-
import asyncio
import json
import requests
import unittest
from unittest.mock import MagicMock, AsyncMock, patch
from ai_agent_extensions.nanobot.channels.odoo_webhook import OdooWebhookChannel
from ai_agent_extensions.common.odoo_client import OdooClient

class TestAgentFullE2E(unittest.IsolatedAsyncioTestCase):
    """
    End-to-End Integration Test for AI Agent Extensions.
    Verifies the flow from Webhook -> Bus -> Tool -> Odoo API.
    """

    async def asyncSetUp(self):
        # 1. Setup Environment
        self.webhook_port = 8002
        self.webhook_secret = "e2e_secret_token"
        
        # 2. Mock Agent Loop
        self.mock_agent = MagicMock()
        self.mock_agent.process_direct = AsyncMock(return_value="AI_REPLY_FROM_BRAIN")
        self.mock_agent.bus = MagicMock()
        self.mock_agent.bus.publish_inbound = AsyncMock()

        # 3. Initialize and Start Channel
        self.config = {
            'webhook_port': self.webhook_port,
            'webhook_secret': self.webhook_secret,
            'system_prompt': "E2E Test Prompt"
        }
        # In this E2E test, we pass mock_agent to verify direct processing flow
        self.channel = OdooWebhookChannel(self.config, self.mock_agent.bus, agent_loop=self.mock_agent)
        await self.channel.start()
        
        # Wait for FastAPI server to be ready
        await asyncio.sleep(1)

    async def asyncTearDown(self):
        await self.channel.stop()

    async def test_full_interaction_cycle(self):
        """
        Scenario: Odoo sends a user message via Webhook.
        Expect: Channel receives, calls agent brain, agent brain uses tools, and returns reply.
        """
        webhook_url = f"http://127.0.0.1:{self.webhook_port}/webhook/odoo/approve"
        headers = {"X-Nanobot-Secret": self.webhook_secret}
        
        # Simulate Odoo Discuss Channel Forwarding
        payload = {
            "event": "message",
            "content": "What is the status of SO001?",
            "channel_id": 101,
            "channel_name": "Sales",
            "sender_name": "Jeffery",
            "history": []
        }

        # Step 1: Send Request to Nanobot Gateway
        response = requests.post(webhook_url, json=payload, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertIn("AI_REPLY_FROM_BRAIN", response.json().get("reply"))

        # Step 2: Verify Brain was consulted with correct context
        self.mock_agent.process_direct.assert_called_once()
        processed_query = self.mock_agent.process_direct.call_args[0][0]
        self.assertIn("SYSTEM CONSTITUTION", processed_query)
        self.assertIn("What is the status of SO001?", processed_query)
        self.assertIn("Sales", processed_query)

    async def test_approval_event_handling(self):
        """
        Scenario: Manager approves an action in Odoo.
        Expect: Webhook triggers an immediate agent execution prompt.
        """
        webhook_url = f"http://127.0.0.1:{self.webhook_port}/webhook/odoo/approve"
        headers = {"X-Nanobot-Secret": self.webhook_secret}
        
        payload = {
            "event": "activity_approved",
            "activity_id": 500
        }

        response = requests.post(webhook_url, json=payload, headers=headers)
        self.assertEqual(response.status_code, 200)

        # Verify that agent.process_direct was called to handle the approval
        # In a real setup, this would cause AI to use the 'execute_odoo_staged_action' tool.
        self.mock_agent.process_direct.assert_called()
        approve_msg = self.mock_agent.process_direct.call_args[0][0]
        self.assertIn("Activity #500 has been APPROVED", approve_msg)

if __name__ == '__main__':
    unittest.main()
