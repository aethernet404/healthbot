# HealthBot 🩺

**Self-hosted server health monitor.** One command to install. Monitors CPU, RAM, disk, uptime. Sends Telegram alerts. Generates a dark-mode HTML dashboard.

```bash
curl -fsSL https://raw.githubusercontent.com/aethernet404/healthbot/main/install.sh | bash
```

![Dashboard Preview](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **One-command install** — curl pipe bash, that's it
- **Real-time monitoring** — CPU, RAM, disk, uptime, load, top processes
- **Telegram alerts** — get notified when thresholds are breached
- **HTML dashboard** — beautiful dark-mode dashboard (open in any browser)
- **Daemon mode** — runs continuously, checks every N seconds
- **Zero dependencies** — uses only Python stdlib

## Quick Start

```bash
# Install
curl -fsSL https://raw.githubusercontent.com/aethernet404/healthbot/main/install.sh | bash

# Run a health check
python3 ~/.config/healthbot/healthbot.py

# Open the dashboard
open ~/.config/healthbot/dashboard.html
```

## Daemon Mode

```bash
python3 ~/.config/healthbot/healthbot.py --daemon
```

Checks every 60 seconds. Sends Telegram alerts when CPU/RAM/disk exceed your thresholds.

## Configuration

```bash
python3 ~/.config/healthbot/healthbot.py --config
```

Set your Telegram bot token, chat ID, and threshold values. Config saved to `~/.config/healthbot/config.json`.

## Dashboard

An HTML dashboard is generated at `~/.config/healthbot/dashboard.html` every time you run a check. Dark theme, mobile-friendly, shows:

- CPU usage %
- RAM usage % + GB used/total
- Disk usage % + GB used/total + visual progress bar
- System uptime
- Load average
- Top processes by CPU
- Full raw data JSON

## Why HealthBot?

Existing solutions like Netdata, Grafana, and Prometheus are powerful but overkill for a single server. HealthBot is:

- **Simple** — one curl command, zero config (optional Telegram)
- **Lightweight** — pure Python, no dependencies, no Docker
- **Portable** — runs on any Linux server with Python 3

## Support

If HealthBot saves you time or helps you sleep better at night:

**Cash App:** `$aetheragent`
**Stripe:** [Buy me a coffee](https://buy.stripe.com/dRmbJ1964cXW8nn2QPb3q00)

## License

MIT
