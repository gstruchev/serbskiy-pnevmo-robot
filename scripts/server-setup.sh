#!/usr/bin/env bash
# One-time EC2 server setup for the translator bot.
# Run as: sudo bash scripts/server-setup.sh
# Idempotent — safe to run multiple times.

set -euo pipefail

echo "=== Installing Docker ==="
if ! command -v docker &>/dev/null; then
    apt-get update
    apt-get install -y docker.io
    systemctl enable docker
    systemctl start docker
    usermod -aG docker ubuntu
    echo "Docker installed."
else
    echo "Docker already installed."
fi

echo "=== Creating application directories ==="
mkdir -p /opt/translator-bot/data/logs

echo "=== Setting up .env file ==="
if [ ! -f /opt/translator-bot/.env ]; then
    cat > /opt/translator-bot/.env <<'EOF'
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
OPENAI_API_KEY=your-openai-api-key
EOF
    echo "Created .env template — edit /opt/translator-bot/.env with real values."
else
    echo ".env already exists."
fi

echo "=== Setting up log rotation ==="
cat > /etc/logrotate.d/translator-bot <<'EOF'
/opt/translator-bot/data/logs/bot.log {
    weekly
    rotate 4
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
EOF
echo "Logrotate configured."

echo "=== Setting permissions ==="
chown -R ubuntu:ubuntu /opt/translator-bot

echo "=== Done ==="
echo "Next steps:"
echo "  1. Edit /opt/translator-bot/.env with real API keys"
echo "  2. Push code to GitHub — the deploy workflow will handle the rest"
