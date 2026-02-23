# Odoo AI Agent Full-Stack Deployment Guide
# Odoo AI Agent 全栈部署与运维手册 (V1.6)

本指南指导如何部署 Odoo 17.0、AI Agent 框架及集成扩展，并使用统一管理脚本进行日常运维。

---

## 1. Odoo 17.0 端准备

### 1.1 安装集成模块
1. 将 `chatbot_ai_agent` 目录拷贝至 Odoo `addons`。
2. 安装 **"AI ChatBot Agent (Auditable Action)"** 模块。

### 1.2 系统配置
1. 前往 **Settings > AI Agent** 配置 LLM 参数及 Webhook Secret。
2. 前往 **AI Agent > Skills** 定义业务技能并 **Publish**。

---

## 2. 扩展端部署与运维 (Extensions & Ops)

我们提供了统一的运维脚本 `agent_ctl.sh`，集成了安装、同步、启停及监控功能。

### 2.1 首次初始化 (Initialization)
运行以下命令进行环境安装、安全自检及首次配置同步：
```bash
cd ai_agent_extensions
./agent_ctl.sh init <nanobot|openclaw> http://odoo-url:8069 db_name user password
```

### 2.2 服务启停 (Service Control)
初始化完成后，可使用简短命令管理服务：
```bash
# 启动服务
./agent_ctl.sh start <nanobot|openclaw>

# 停止服务
./agent_ctl.sh stop <nanobot|openclaw>

# 重启服务
./agent_ctl.sh restart <nanobot|openclaw>
```

### 2.3 状态监控与日志 (Monitor)
```bash
# 查看运行状态
./agent_ctl.sh status <nanobot|openclaw>

# 实时查看 AI 运行日志
./agent_ctl.sh logs <nanobot|openclaw>
```

### 2.4 技能同步 (Synchronization)
当您在 Odoo 端修改了 Skill 内容后，运行此命令快速同步，无需重启：
```bash
./agent_ctl.sh sync <nanobot|openclaw>
```

---

## 3. 核心能力对等表

| 能力维度 | 工具名称 (Tools) | 说明 |
| :--- | :--- | :--- |
| **读 (Read)** | `search_odoo_records` | 搜索业务单据 |
| | `get_odoo_record_detail` | 获取记录详细字段 |
| **写 (Write)** | `create_odoo_record` | 创建新记录 |
| | `write_odoo_record` | 修改记录字段 |
| **动 (Execute)**| `call_odoo_method` | 直接执行 Odoo 方法 |
| | `propose_odoo_action` | **[安全]** 发起 Chatter 审核提议 |
| **测 (Inspect)**| `get_odoo_model_metadata`| 探测 17.0 必填/隐藏逻辑 |
| **知 (RAG)** | `search_knowledge_base` | 检索 `chatbot_ai_kb` 知识库 |

---

## 4. 常见问题 (FAQ)

*   **部署报错**: 检查 `agent_ctl.sh init` 过程中的测试输出，确保网络畅通。
*   **安全认证**: 确保 Agent 端的 Secret 与 Odoo 设置一致。

---
*V1.6 | 2026-02-22 | Agent Operations Management Version*
