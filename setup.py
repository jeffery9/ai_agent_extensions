# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

setup(
    name="odoo-ai-agent-extensions",
    version="1.1.0",
    description="Unified extensions for Odoo 17.0 integration with Nanobot and OpenClaw",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "odoo-ai-init=ai_agent_extensions.common.provision:provision",
            "odoo-nanobot-webhook=ai_agent_extensions.nanobot.webhook_server:run_server",
        ],
    },
)
