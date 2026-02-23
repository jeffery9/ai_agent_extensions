#!/bin/bash

# ========================================================
# Odoo AI Agent Unified Operations Manager
# Integrates: Init, Sync, Start, Stop, Status, Logs
# ========================================================

set -e

# --- Default Configuration ---
COMMAND=$1
AGENT_TYPE=${2:-"nanobot"}
ODOO_URL=${3:-"http://localhost:8069"}
ODOO_DB=${4:-"my_db"}
ODOO_USER=${5:-"admin"}
ODOO_PASS=${6:-"admin"}

# Process Files
PID_DIR="/tmp/odoo_ai_agent"
mkdir -p "$PID_DIR"
PID_FILE="$PID_DIR/${AGENT_TYPE}_gateway.pid"
WEBHOOK_PID_FILE="$PID_DIR/nanobot_webhook.pid"

# Colors for UX
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

show_help() {
    echo -e "${BLUE}Odoo AI Agent Control Tool${NC}"
    echo "Usage: $0 {init|sync|start|stop|restart|status|logs} [agent_type] [url] [db] [user] [pass]"
    echo ""
    echo "Commands:"
    echo "  init    : First-time setup (pip install, self-test, sync config)"
    echo "  sync    : Pull latest Skills and Meta from Odoo"
    echo "  start   : Run Agent Gateway in background"
    echo "  stop    : Kill Agent processes"
    echo "  restart : Stop and then Start"
    echo "  status  : Show if Agent is running"
    echo "  logs    : Tail the latest log files"
    echo ""
    echo "Current Defaults: agent=$AGENT_TYPE, url=$ODOO_URL"
}

if [ -z "$COMMAND" ] || [ "$COMMAND" == "help" ]; then
    show_help
    exit 0
fi

case "$COMMAND" in
    init)
        echo -e "${GREEN}[*] 1. Installing Odoo AI Package...${NC}"
        pip install -e . -q
        echo -e "${GREEN}[*] 2. Running Logic Self-Tests...${NC}"
        export PYTHONPATH=$PYTHONPATH:.
        python3 tests/test_agent_e2e_full.py
        echo -e "${GREEN}[*] 3. Syncing Initial Resources from Odoo...${NC}"
        odoo-ai-init --agent "$AGENT_TYPE" --url "$ODOO_URL" --db "$ODOO_DB" --login "$ODOO_USER" --password "$ODOO_PASS"
        echo -e "${GREEN}[OK] Initialization Complete.${NC}"
        ;;

    sync)
        echo -e "${YELLOW}[*] Refreshing Skills from Odoo...${NC}"
        odoo-ai-init --agent "$AGENT_TYPE" --url "$ODOO_URL" --db "$ODOO_DB" --login "$ODOO_USER" --password "$ODOO_PASS"
        echo -e "${GREEN}[OK] Done.${NC}"
        ;;

    start)
        if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
            echo -e "${RED}[!] Agent is already running (PID: $(cat $PID_FILE))${NC}"
            exit 1
        fi
        echo -e "${GREEN}[*] Starting Odoo AI Agent ($AGENT_TYPE)...${NC}"
        if [ "$AGENT_TYPE" == "nanobot" ]; then
            nohup odoo-nanobot-webhook 8000 > nanobot_webhook.log 2>&1 &
            echo $! > "$WEBHOOK_PID_FILE"
            nohup nanobot gateway > nanobot_gateway.log 2>&1 &
            echo $! > "$PID_FILE"
        else
            nohup openclaw gateway > openclaw_gateway.log 2>&1 &
            echo $! > "$PID_FILE"
        fi
        echo -e "${GREEN}[OK] Gateway started in background.${NC}"
        ;;

    stop)
        echo -e "${YELLOW}[*] Shutting down AI Agent...${NC}"
        [ -f "$PID_FILE" ] && kill $(cat "$PID_FILE") && rm "$PID_FILE" || echo "Gateway not running."
        [ -f "$WEBHOOK_PID_FILE" ] && kill $(cat "$WEBHOOK_PID_FILE") && rm "$WEBHOOK_PID_FILE" || echo "Webhook not running."
        echo -e "${GREEN}[OK] Cleaned up.${NC}"
        ;;

    restart)
        $0 stop "$AGENT_TYPE"
        sleep 2
        $0 start "$AGENT_TYPE" "$ODOO_URL" "$ODOO_DB" "$ODOO_USER" "$ODOO_PASS"
        ;;

    status)
        if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
            echo -e "${GREEN}● RUNNING${NC} (PID: $(cat $PID_FILE)) Agent: $AGENT_TYPE"
        else
            echo -e "${RED}○ STOPPED${NC} Agent: $AGENT_TYPE"
        fi
        ;;

    logs)
        echo -e "${BLUE}[*] Tailing logs for $AGENT_TYPE (Ctrl+C to exit)...${NC}"
        tail -f "${AGENT_TYPE}_gateway.log"
        ;;

    *)
        show_help
        exit 1
        ;;
esac
