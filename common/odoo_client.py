# -*- coding: utf-8 -*-
import requests
import json
import logging

logger = logging.getLogger("ai_agent.common.odoo")

class OdooClient:
    """Shared Odoo JSON-RPC client for all agent frameworks."""
    def __init__(self, url, db, login, password):
        self.url = url
        self.db = db
        self.login = login
        self.password = password
        self.uid = None
        self.session_id = None
        self._authenticate()

    def _authenticate(self):
        auth_url = f"{self.url}/web/session/authenticate"
        payload = {"jsonrpc": "2.0", "params": {"db": self.db, "login": self.login, "password": self.password}}
        response = requests.post(auth_url, json=payload)
        res = response.json()
        if res.get('result'):
            self.uid = res['result']['uid']
            self.session_id = response.cookies.get('session_id')
        else:
            raise Exception("Authentication failed with Odoo")

    def call(self, path, params=None):
        url = f"{self.url}{path}"
        payload = {"jsonrpc": "2.0", "params": params or {}}
        cookies = {'session_id': self.session_id} if self.session_id else None
        response = requests.post(url, json=payload, cookies=cookies)
        res = response.json()
        if 'error' in res:
            raise Exception(f"Odoo error: {res['error'].get('data', {}).get('message')}")
        return res.get('result')

    def mcp_call(self, tool_name, arguments=None):
        """Official MCP tools/call pattern."""
        return self.call("/chatbot_ai_agent/mcp", {
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments or {}
            }
        })
