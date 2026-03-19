# AI Translator Bot

Personal Telegram bot that translates text and images between languages using OpenAI GPT-4o-mini and Tesseract OCR.

## Local Development

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
brew install tesseract tesseract-lang    # macOS

cp .env.example .env
# Edit .env — add TELEGRAM_BOT_TOKEN and OPENAI_API_KEY

python -m bot.main
```

## Docker (local)

```bash
docker compose up --build
```

## Deploy to EC2

### 1. Launch EC2 instance
- **Type**: t2.micro (Free Tier)
- **Region**: us-east-1
- **OS**: Ubuntu 22.04 LTS
- **Storage**: 10 GB EBS
- **Security Group**: Allow SSH (port 22) from your IP only

### 2. Setup server
```bash
ssh -i your-key.pem ubuntu@<SERVER_IP>
# Upload and run the setup script:
sudo bash scripts/server-setup.sh
# Edit /opt/translator-bot/.env with real API keys
```

### 3. Configure GitHub Secrets
Add these to your repo → Settings → Secrets → Actions:

| Secret | Value |
|--------|-------|
| `TELEGRAM_BOT_TOKEN` | Telegram bot token |
| `OPENAI_API_KEY` | OpenAI API key |
| `DOCKERHUB_USERNAME` | DockerHub username |
| `DOCKERHUB_TOKEN` | DockerHub access token |
| `SERVER_IP` | EC2 public IP |
| `SSH_PRIVATE_KEY` | Contents of your .pem key |

### 4. Deploy
Push to `main` branch — GitHub Actions builds, pushes to DockerHub, and deploys to EC2 automatically.

Or trigger manually: Actions → Deploy → Run workflow.

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Main menu |
| `/language` | Change translation languages |
| `/settings` | View current settings |
| `/help` | Usage instructions |

## Architecture

```
bot/          — entry point, config, health endpoint
handlers/     — Telegram command & message handlers
router/       — message type routing
processors/   — text & image processing pipeline
services/     — AI translation + OCR service
storage/      — user settings (SQLite)
scripts/      — server setup script
logrotate/    — log rotation config
```
