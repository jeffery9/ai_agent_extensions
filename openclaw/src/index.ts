import type { OpenClawPluginApi } from "@openclaw/plugin-sdk";
import axios from "axios";

/**
 * OpenClaw Odoo Integration (Standardized MCP Edition)
 */

export default function (api: OpenClawPluginApi) {
  
  // Generic MCP Tool Call Wrapper
  const mcpCall = async (account: any, toolName: string, args: any) => {
    try {
      const response = await axios.post(`${account.url}/chatbot_ai_agent/mcp`, {
        jsonrpc: "2.0",
        method: "tools/call",
        params: { name: toolName, arguments: args || {} }
      });
      // MCP response format: { content: [{ type: 'text', text: '...' }] }
      return response.data.result?.content?.[0]?.text || "OK";
    } catch (e) {
      return `Error: ${String(e)}`;
    }
  };

  // 1. HTTP Route for UI
  api.registerHttpRoute({
    path: "/odoo/ask",
    handler: async (req: any, res: any) => {
      const { message, context } = req.body;
      const result = await api.runtime.gatewayRequest("agent.execute", {
        agentId: "odoo",
        message: message,
        sessionKey: `odoo:${context.channel_id}`,
        deliver: false,
      });
      res.json({ status: "success", reply: result.content });
    },
  });

  // 2. Register Standardized Tools
  api.registerTool({
    name: "search_odoo_records",
    execute: async (args: any) => await mcpCall(args.account, "search_records", args)
  });

  api.registerTool({
    name: "get_odoo_record_detail",
    execute: async (args: any) => await mcpCall(args.account, "get_record", args)
  });

  api.registerTool({
    name: "create_odoo_record",
    execute: async (args: any) => await mcpCall(args.account, "create_record", args)
  });

  api.registerTool({
    name: "write_odoo_record",
    execute: async (args: any) => await mcpCall(args.account, "write_record", args)
  });

  api.registerTool({
    name: "call_odoo_method",
    execute: async (args: any) => await mcpCall(args.account, "call_method", args)
  });

  api.registerTool({
    name: "propose_odoo_action",
    execute: async (args: any) => await mcpCall(args.account, "create_activity", args)
  });

  api.registerTool({
    name: "get_odoo_model_metadata",
    execute: async (args: any) => await mcpCall(args.account, "get_model_metadata", args)
  });

  api.registerTool({
    name: "search_knowledge_base",
    execute: async (args: any) => await mcpCall(args.account, "search_kb", args)
  });

  // 3. Channel Registration
  api.registerChannel({
    plugin: {
      id: "odoo",
      meta: { id: "odoo", label: "Odoo" },
      capabilities: { chatTypes: ["direct", "group"] },
      outbound: {
        deliveryMode: "direct",
        sendText: async ({ text, threadId, account }: any) => {
          await axios.post(`${account.url}/jsonrpc`, {
            jsonrpc: "2.0", method: "call",
            params: { model: "discuss.channel", method: "message_post", args: [Number(threadId)], kwargs: { body: text } }
          });
          return { ok: true };
        }
      }
    }
  });
}
