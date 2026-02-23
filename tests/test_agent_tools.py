# -*- coding: utf-8 -*-
import unittest
import json
from unittest.mock import MagicMock, patch

# Shared components
from ai_agent_extensions.common.odoo_client import OdooClient
from ai_agent_extensions.nanobot.tools.data_query import OdooGetRecordTool
from ai_agent_extensions.nanobot.tools.kb_search import OdooKbSearchTool
from ai_agent_extensions.nanobot.tools.metadata import OdooModelInfoTool

class TestAgentToolsStandardization(unittest.TestCase):
    """
    Unit tests to ensure AI Agent Tools are correctly following the 
    MCP (Model Context Protocol) standardization.
    """

    def setUp(self):
        # 1. Mock the Odoo Client
        self.mock_client = MagicMock(spec=OdooClient)
        
        # Define a standard MCP successful response
        # {"jsonrpc": "2.0", "result": {"content": [{"type": "text", "text": "..."}]}}
        self.standard_mcp_result = {
            "content": [
                {
                    "type": "text",
                    "text": "SUCCESSFUL_PAYLOAD"
                }
            ]
        }
        self.mock_client.mcp_call.return_value = self.standard_mcp_result

    def test_get_record_tool_mcp_format(self):
        """Verify that OdooGetRecordTool calls the standard tools/call method."""
        tool = OdooGetRecordTool(self.mock_client)
        
        # AI triggers tool
        asyncio_mock = MagicMock() # Simulate async execution if needed, but here we test sync wrapper
        import asyncio
        result = asyncio.run(tool.execute(model="sale.order", res_id=42, fields=["name", "amount_total"]))

        # Check call parameters
        self.mock_client.mcp_call.assert_called_once_with(
            "get_record", 
            {
                "model": "sale.order",
                "res_id": 42,
                "fields": ["name", "amount_total"]
            }
        )
        self.assertEqual(result, "SUCCESSFUL_PAYLOAD")

    def test_kb_search_tool_rag_integration(self):
        """Verify the RAG Search tool follows the standardized naming."""
        tool = OdooKbSearchTool(self.mock_client)
        
        import asyncio
        asyncio.run(tool.execute(query="Odoo 17 features", limit=3))

        self.mock_client.mcp_call.assert_called_with(
            "search_kb",
            {
                "query": "Odoo 17 features",
                "limit": 3
            }
        )

    def test_metadata_tool_17_logic(self):
        """Verify the Metadata inspection tool naming."""
        tool = OdooModelInfoTool(self.mock_client)
        
        import asyncio
        asyncio.run(tool.execute(model="crm.lead"))

        self.mock_client.mcp_call.assert_called_with(
            "get_model_metadata",
            {"model": "crm.lead"}
        )

    def test_mcp_client_rpc_wrapping(self):
        """Test the low-level OdooClient.mcp_call to ensure JSON-RPC 2.0 wrapping."""
        # Here we mock the raw requests.post to see what's actually sent over wire
        client = OdooClient("http://odoo", "db", "user", "pass")
        client.session_id = "test_session"
        
        with patch('requests.post') as mock_post:
            # Mock the JSON-RPC wrapper return
            mock_post.return_value.json.return_value = {"result": "OK"}
            
            client.mcp_call("test_tool", {"arg1": "val1"})
            
            # Verify the wire format
            actual_json = mock_post.call_args[1]['json']
            self.assertEqual(actual_json['method'], 'tools/call')
            self.assertEqual(actual_json['params']['name'], 'test_tool')
            self.assertEqual(actual_json['params']['arguments']['arg1'], 'val1')

if __name__ == '__main__':
    unittest.main()
