#!/bin/bash
# HealthBot Installer
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo -e "${BLUE}  HealthBot — Server Health Monitor${NC}"
echo -e "${BLUE}  One-command install${NC}"
echo -e "${BLUE}═══════════════════════════════════════${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[!] Python 3 required. Install it first.${NC}"
    exit 1
fi

echo -e "${GREEN}[✓] Python 3 found${NC}"

# Create directories
mkdir -p ~/.config/healthbot

# Download healthbot.py
echo -e "${BLUE}[.] Downloading healthbot.py...${NC}"
curl -sL "https://raw.githubusercontent.com/aethernet404/healthbot/main/healthbot.py" -o /tmp/healthbot.py 2>/dev/null
if [ -f /tmp/healthbot.py ] && [ -s /tmp/healthbot.py ]; then
    mv /tmp/healthbot.py ~/.config/healthbot/healthbot.py
    chmod +x ~/.config/healthbot/healthbot.py
    echo -e "${GREEN}[✓] Downloaded to ~/.config/healthbot/healthbot.py${NC}"
else
    echo -e "${RED}[!] Download failed. Check internet or try manually.${NC}"
    exit 1
fi

# Create symlink
ln -sf ~/.config/healthbot/healthbot.py ~/healthbot 2>/dev/null || true

# Run setup
echo ""
echo -e "${BLUE}Running setup...${NC}"
python3 ~/.config/healthbot/healthbot.py --config

echo ""
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo -e "${GREEN}  HealthBot installed!${NC}"
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo ""
echo "  Quick check:  python3 ~/.config/healthbot/healthbot.py"
echo "  Dashboard:    ~/.config/healthbot/dashboard.html"
echo "  Config:       ~/.config/healthbot/config.json"
echo "  Daemon mode:  python3 ~/.config/healthbot/healthbot.py --daemon"
echo ""
echo "  Re-run setup: python3 ~/.config/healthbot/healthbot.py --config"
echo ""
echo -e "${BLUE}  Like it? Buy me a coffee:${NC}"
echo "    Cash App: \$aetheragent"
echo "    Stripe:   https://buy.stripe.com/dRmbJ1964cXW8nn2QPb3q00"
echo ""
