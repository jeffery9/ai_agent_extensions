# -*- coding: utf-8 -*-
import os
import json
import argparse
from ai_agent_extensions.common.odoo_client import OdooClient

def provision():
    """Unified CLI tool to sync config and skills from Odoo to local AI Agent workspace."""
    parser = argparse.ArgumentParser(description="Provision AI Agent workspace from Odoo")
    
    # Odoo Connection
    parser.add_argument("--url", required=True, help="Odoo URL (e.g. http://localhost:8069)")
    parser.add_argument("--db", required=True, help="Odoo Database name")
    parser.add_argument("--login", required=True, help="Odoo Login")
    parser.add_argument("--password", required=True, help="Odoo Password")
    
    # Agent Choice
    parser.add_argument("--agent", choices=['nanobot', 'openclaw'], default='nanobot', 
                        help="Target Agent framework to provision")
    
    # Custom Paths
    parser.add_argument("--path", help="Custom root directory for the agent (defaults to ~/.nanobot or ~/.openclaw)")

    args = parser.parse_args()
    
    # 1. Initialize Odoo Client and Pull Data
    client = OdooClient(args.url, args.db, args.login, args.password)
    print(f"[*] Syncing from Odoo: {args.url} (DB: {args.db})...")
    
    # Standard MCP JSON-RPC 2.0 call
    init_data = client.call("/chatbot_ai_agent/mcp", {
        "method": "odoo/init_config",
        "params": {}
    })
    
    config_from_odoo = init_data.get('config', {})
    skills_from_odoo = init_data.get('skills', {})
    
    # 2. Determine Paths
    home = os.path.expanduser("~")
    root_dir = args.path or os.path.join(home, f".{args.agent}")
    os.makedirs(root_dir, exist_ok=True)

    # 3. Agent Specific Configuration
    if args.agent == 'nanobot':
        provision_nanobot(root_dir, config_from_odoo, skills_from_odoo, args.url)
    elif args.agent == 'openclaw':
        provision_openclaw(root_dir, config_from_odoo, skills_from_odoo, args.url)

    print(f"\n[OK] Provisioning for '{args.agent}' complete at {root_dir}")

def provision_nanobot(root_dir, config, skills, odoo_url):
    """Nanobot-specific folder structure and config."""
    # Config file
    config_path = os.path.join(root_dir, "config.json")
    # Add Odoo connection for nanobot internal tools
    config['odoo_connection'] = {
        "url": odoo_url,
        "db": "..." # Sensitive info usually not synced back for security, or use placeholders
    }
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4)
    print(f"  - Generated config: {config_path}")

    # Skills: workspace/skills/<name>/SKILL.md
    skills_root = os.path.join(root_dir, "workspace", "skills")
    save_skills(skills_root, skills)

def provision_openclaw(root_dir, config, skills, odoo_url):
    """OpenClaw-specific structure (mcporter + skills)."""
    # 1. mcporter.json
    mcp_config = {
        "mcpServers": {
            "odoo": {
                "url": f"{odoo_url}/chatbot_ai_agent/mcp",
                "headers": { "X-Nanobot-Secret": config.get('webhook_secret', '') }
            }
        }
    }
    mcp_path = os.path.join(root_dir, "config", "mcporter.json")
    os.makedirs(os.path.dirname(mcp_path), exist_ok=True)
    with open(mcp_path, 'w', encoding='utf-8') as f:
        json.dump(mcp_config, f, indent=4)
    print(f"  - Generated MCP config: {mcp_path}")

    # 2. Skills: skills/<name>/SKILL.md
    skills_root = os.path.join(root_dir, "skills")
    save_skills(skills_root, skills)

def save_skills(root_path, skills_data):
    """Shared logic to save Skill.md and Assets."""
    for name, data in skills_data.items():
        skill_dir = os.path.join(root_path, name)
        os.makedirs(skill_dir, exist_ok=True)
        
        # 1. META.json
        if data.get('meta'):
            with open(os.path.join(skill_dir, "META.json"), 'w', encoding='utf-8') as f:
                json.dump(data['meta'], f, indent=4)

        # 2. SKILL.md (Assembled with Hierarchical YAML Meta)
        meta = data.get('meta', {})
        header = f"""---
name: {name}
description: {meta.get('summary', '')}
license: {meta.get('license', 'Proprietary')}
metadata:
  author: {meta.get('author', 'ai-suite')}
  version: "{meta.get('version', '1.0')}"
compatibility: {meta.get('compatibility', '')}
---

"""
        content = header + data.get('content', '')
        with open(os.path.join(skill_dir, "SKILL.md"), 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Assets
        if data.get('assets'):
            assets_dir = os.path.join(skill_dir, "assets")
            os.makedirs(assets_dir, exist_ok=True)
            for asset in data['assets']:
                with open(os.path.join(assets_dir, asset['name']), 'w', encoding='utf-8') as f:
                    f.write(asset['content'])
        
        print(f"  - Synced Skill: {name}")

if __name__ == "__main__":
    provision()
