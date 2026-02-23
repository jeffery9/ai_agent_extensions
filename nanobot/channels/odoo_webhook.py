# -*- coding: utf-8 -*-
import logging
from typing import Any, Optional
from fastapi import FastAPI, Request, HTTPException
import uvicorn
import asyncio

class OdooWebhookChannel:
    """
    Odoo Webhook Channel. Acts as a bridge between Odoo and nanobot.
    """
    name = "odoo_webhook"

    def __init__(self, config: Any, bus: Any, agent_loop: Any = None):
        self.config = config
        self.bus = bus
        self.agent = agent_loop # For direct processing
        self.app = FastAPI(title="Nanobot Odoo Webhook")
        self.server = None
        self._setup_routes()

    def _setup_routes(self):
        @self.app.post("/webhook/odoo/approve")
        async def handle_approval(request: Request):
            secret_token = self.config.get('webhook_secret')
            if secret_token and request.headers.get("X-Nanobot-Secret") != secret_token:
                raise HTTPException(status_code=403, detail="Invalid Secret")

            data = await request.json()
            event = data.get("event")
            
            if event == "activity_approved":
                activity_id = data.get("activity_id")
                msg = f"System: AI Activity #{activity_id} has been APPROVED. Please execute now."
                if self.agent:
                    await self.agent.process_direct(msg, session_key=f"odoo_approve_{activity_id}")
                return {"status": "ok"}
            
            elif event == "message":
                content = data.get("content")
                channel_id = data.get("channel_id")
                channel_name = data.get("channel_name", "Unknown")
                assigned_skills = data.get("assigned_skills", [])
                
                # 1. Global System Prompt from Odoo config
                global_prompt = self.config.get('system_prompt', "You are a professional Odoo AI Assistant.")
                
                # 2. Contextual Prefix (referring to assembled SKILL.md)
                context_prefix = ""
                if assigned_skills:
                    context_prefix = f"Assigned Skills: {', '.join(assigned_skills)}. Refer to their respective SKILL.md for metadata.\n"
                else:
                    context_prefix = f"Context: Chatting in channel '{channel_name}'.\n"
                
                full_query = f"### SYSTEM CONSTITUTION\n{global_prompt}\n\n### CURRENT CONTEXT\n{context_prefix}{content}"

                if self.agent:
                    reply = await self.agent.process_direct(
                        full_query,
                        session_key=f"odoo_channel_{channel_id}",
                        channel="odoo_discuss",
                        chat_id=str(channel_id)
                    )
                    return {"status": "ok", "reply": reply}
                return {"status": "ok", "message": "Agent not initialized"}

    async def start(self):
        port = int(self.config.get('webhook_port', 8000))
        config = uvicorn.Config(self.app, host="0.0.0.0", port=port, log_level="info")
        self.server = uvicorn.Server(config)
        asyncio.create_task(self.server.serve())
        logging.info(f"Odoo Webhook Channel started on port {port}")

    async def stop(self):
        if self.server:
            await self.server.shutdown()
