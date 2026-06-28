#!/usr/bin/env python3
"""
HealthBot — Self-hosted server health monitor.
Monitors CPU, RAM, disk, uptime, and network.
Sends Telegram alerts when thresholds are breached.
Generates an HTML dashboard.

Usage:
  python3 healthbot.py              # Run once, show dashboard
  python3 healthbot.py --daemon     # Run every 60s with alerts
  python3 healthbot.py --config     # Interactive setup
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

VERSION = "1.0.0"
CONFIG_DIR = Path.home() / ".config" / "healthbot"
CONFIG_FILE = CONFIG_DIR / "config.json"
DASHBOARD_FILE = CONFIG_DIR / "dashboard.html"

DEFAULT_CONFIG = {
    "telegram_bot_token": "",
    "telegram_chat_id": "",
    "cpu_threshold": 90,
    "ram_threshold": 90,
    "disk_threshold": 90,
    "check_interval": 60,
    "enable_alerts": False,
    "enable_dashboard": True,
    "dashboard_port": 8080
}


def get_config():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return dict(DEFAULT_CONFIG)


def save_config(cfg):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2))


def run_cmd(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return r.stdout.strip()
    except Exception:
        return "N/A"


def get_health():
    now = datetime.now().isoformat()
    
    # CPU
    cpu = run_cmd(["sh", "-c", "top -bn1 | grep 'Cpu(s)' | awk '{print $2+$4}'"])
    try:
        cpu_pct = round(float(cpu), 1)
    except:
        cpu_pct = run_cmd(["sh", "-c", "grep 'cpu ' /proc/stat | awk '{usage=($2+$4)*100/($2+$4+$5)} END {print usage}'"])
        try:
            cpu_pct = round(float(cpu_pct), 1)
        except:
            cpu_pct = 0.0

    # RAM
    try:
        mem = run_cmd(["free", "-m"])
        mem_lines = mem.split("\n")
        mem_parts = mem_lines[1].split()
        ram_total = int(mem_parts[1])
        ram_used = int(mem_parts[2])
        ram_pct = round((ram_used / ram_total) * 100, 1)
    except:
        ram_total = ram_used = ram_pct = 0

    # Disk
    try:
        df = shutil.disk_usage("/")
        disk_total = df.total // (1024**3)
        disk_used = df.used // (1024**3)
        disk_pct = round((df.used / df.total) * 100, 1)
    except:
        disk_total = disk_used = disk_pct = 0

    # Uptime
    uptime = run_cmd(["uptime", "-p"]).replace("up ", "")
    if not uptime or uptime == "N/A":
        uptime_secs = run_cmd(["cat", "/proc/uptime"])
        uptime = f"{round(float(uptime_secs.split()[0]) / 3600, 1)} hours"

    # Load
    load = run_cmd(["cat", "/proc/loadavg"]).split()[:3]
    load_str = ", ".join(load) if load else "N/A"

    # Network
    hostname = run_cmd(["hostname"])
    ip = run_cmd(["sh", "-c", "hostname -I | awk '{print $1}'"])

    # Top processes by CPU
    top_procs = run_cmd(["ps", "aux", "--sort=-%cpu", "--headers"])

    return {
        "timestamp": now,
        "hostname": hostname,
        "ip": ip,
        "cpu_pct": cpu_pct,
        "ram_pct": ram_pct,
        "ram_used_gb": round(ram_used / 1024, 1),
        "ram_total_gb": round(ram_total / 1024, 1),
        "disk_pct": disk_pct,
        "disk_used_gb": disk_used,
        "disk_total_gb": disk_total,
        "uptime": uptime,
        "load": load_str,
        "top_processes": top_procs[:500] if top_procs != "N/A" else "N/A"
    }


def check_alerts(health, cfg):
    issues = []
    if health["cpu_pct"] > cfg["cpu_threshold"]:
        issues.append(f"🔥 CPU at {health['cpu_pct']}% (threshold: {cfg['cpu_threshold']}%)")
    if health["ram_pct"] > cfg["ram_threshold"]:
        issues.append(f"🔥 RAM at {health['ram_pct']}% (threshold: {cfg['ram_threshold']}%)")
    if health["disk_pct"] > cfg["disk_threshold"]:
        issues.append(f"🔥 DISK at {health['disk_pct']}% (threshold: {cfg['disk_threshold']}%)")
    return issues


def send_telegram(msg, cfg):
    if not cfg["telegram_bot_token"] or not cfg["telegram_chat_id"]:
        return
    url = f"https://api.telegram.org/bot{cfg['telegram_bot_token']}/sendMessage"
    data = json.dumps({"chat_id": cfg["telegram_chat_id"], "text": msg, "parse_mode": "HTML"}).encode()
    try:
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"[!] Telegram send failed: {e}")


def generate_dashboard(health):
    pct = health["disk_pct"]
    color = "green" if pct < 70 else ("orange" if pct < 85 else "red")
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HealthBot — {health['hostname']}</title>
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    body {{ font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:#0d1117; color:#c9d1d9; padding:20px; }}
    h1 {{ font-size:1.5rem; margin-bottom:20px; color:#58a6ff; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:15px; margin-bottom:20px; }}
    .card {{ background:#161b22; border:1px solid #30363d; border-radius:8px; padding:16px; }}
    .card h3 {{ font-size:0.75rem; text-transform:uppercase; color:#8b949e; margin-bottom:8px; }}
    .card .value {{ font-size:1.5rem; font-weight:600; color:#f0f6fc; }}
    .card .value.warning {{ color:#d29922; }}
    .card .value.danger {{ color:#f85149; }}
    .bar {{ height:6px; border-radius:3px; background:#21262d; margin-top:8px; overflow:hidden; }}
    .bar-fill {{ height:100%; border-radius:3px; transition:width 0.5s; background:{color}; width:{pct}%; }}
    table {{ width:100%; border-collapse:collapse; font-size:0.8rem; }}
    th, td {{ text-align:left; padding:6px 8px; border-bottom:1px solid #21262d; }}
    th {{ color:#8b949e; }}
    .footer {{ margin-top:20px; font-size:0.7rem; color:#484f58; text-align:center; }}
  </style>
</head>
<body>
  <h1>🩺 {health['hostname']}</h1>
  <div class="grid">
    <div class="card"><h3>CPU</h3><div class="value {'danger' if health['cpu_pct']>90 else 'warning' if health['cpu_pct']>70 else ''}">{health['cpu_pct']}%</div></div>
    <div class="card"><h3>RAM</h3><div class="value {'danger' if health['ram_pct']>90 else 'warning' if health['ram_pct']>70 else ''}">{health['ram_pct']}%</div><div style="font-size:0.7rem;color:#8b949e;">{health['ram_used_gb']}/{health['ram_total_gb']} GB</div></div>
    <div class="card"><h3>Disk</h3><div class="value {'danger' if health['disk_pct']>90 else 'warning' if health['disk_pct']>70 else ''}">{health['disk_pct']}%</div><div class="bar"><div class="bar-fill"></div></div><div style="font-size:0.7rem;color:#8b949e;">{health['disk_used_gb']}/{health['disk_total_gb']} GB</div></div>
    <div class="card"><h3>Uptime</h3><div class="value" style="font-size:1.2rem;">{health['uptime']}</div></div>
    <div class="card"><h3>Load</h3><div class="value" style="font-size:1rem;">{health['load']}</div></div>
    <div class="card"><h3>IP</h3><div class="value" style="font-size:1rem;">{health['ip']}</div></div>
  </div>
  <div class="card" style="margin-bottom:20px;">
    <h3>Top Processes (by CPU)</h3>
    <pre style="font-size:0.7rem;margin-top:8px;overflow-x:auto;">{health['top_processes']}</pre>
  </div>
  <div class="card" style="margin-bottom:20px;">
    <h3>Raw Data</h3>
    <pre style="font-size:0.7rem;margin-top:8px;overflow-x:auto;">{json.dumps({k:v for k,v in health.items() if k != 'top_processes'}, indent=2)}</pre>
  </div>
  <div class="footer">HealthBot v{VERSION} · {health['timestamp']}</div>
</body>
</html>"""
    DASHBOARD_FILE.write_text(html)
    print(f"[+] Dashboard written to {DASHBOARD_FILE}")


def interactive_setup():
    print("=== HealthBot Setup ===")
    cfg = get_config()
    
    tg_token = input(f"Telegram Bot Token [{cfg['telegram_bot_token']}]: ").strip()
    if tg_token:
        cfg["telegram_bot_token"] = tg_token
    
    tg_chat = input(f"Telegram Chat ID [{cfg['telegram_chat_id']}]: ").strip()
    if tg_chat:
        cfg["telegram_chat_id"] = tg_chat
    
    try:
        cpu_t = input(f"CPU Alert Threshold % [{cfg['cpu_threshold']}]: ").strip()
        if cpu_t:
            cfg["cpu_threshold"] = int(cpu_t)
        ram_t = input(f"RAM Alert Threshold % [{cfg['ram_threshold']}]: ").strip()
        if ram_t:
            cfg["ram_threshold"] = int(ram_t)
        disk_t = input(f"Disk Alert Threshold % [{cfg['disk_threshold']}]: ").strip()
        if disk_t:
            cfg["disk_threshold"] = int(disk_t)
    except ValueError:
        print("[!] Invalid number, using defaults")
    
    save_config(cfg)
    print(f"[+] Config saved to {CONFIG_FILE}")
    print("\nTo enable alerts, set your Telegram bot token and chat ID above.")
    print("Dashboard will be generated at ~/.config/healthbot/dashboard.html")
    print("\nRun 'python3 healthbot.py' to check health or 'python3 healthbot.py --daemon' for continuous monitoring.")


def run_once():
    cfg = get_config()
    health = get_health()
    
    print(f"\n{'='*50}")
    print(f"  HealthBot — {health['hostname']}")
    print(f"  {health['timestamp']}")
    print(f"{'='*50}")
    print(f"  CPU:  {health['cpu_pct']}%")
    print(f"  RAM:  {health['ram_pct']}% ({health['ram_used_gb']}/{health['ram_total_gb']} GB)")
    print(f"  Disk: {health['disk_pct']}% ({health['disk_used_gb']}/{health['disk_total_gb']} GB)")
    print(f"  Upt:  {health['uptime']}")
    print(f"  Load: {health['load']}")
    
    issues = check_alerts(health, cfg)
    if issues:
        print(f"\n  ⚠️  Alerts:")
        for i in issues:
            print(f"     {i}")
        send_telegram("HealthBot Alert:\n" + "\n".join(issues), cfg)
    
    if cfg["enable_dashboard"]:
        generate_dashboard(health)
    
    print()


def daemon_mode():
    cfg = get_config()
    print(f"[+] HealthBot daemon mode — checking every {cfg['check_interval']}s")
    print(f"[+] Press Ctrl+C to stop")
    while True:
        health = get_health()
        issues = check_alerts(health, cfg)
        
        if issues:
            print(f"[{datetime.now().isoformat()}] ALERTS: {' | '.join(issues)}")
            send_telegram("🩺 HealthBot Alert:\n" + "\n".join(issues), cfg)
        else:
            print(f"[{datetime.now().isoformat()}] OK — CPU:{health['cpu_pct']}% RAM:{health['ram_pct']}% Disk:{health['disk_pct']}%")
        
        if cfg["enable_dashboard"]:
            generate_dashboard(health)
        
        time.sleep(cfg["check_interval"])


def main():
    parser = argparse.ArgumentParser(description="HealthBot — Server Health Monitor")
    parser.add_argument("--daemon", action="store_true", help="Run continuously with alerts")
    parser.add_argument("--config", action="store_true", help="Interactive setup")
    parser.add_argument("--version", action="store_true", help="Show version")
    args = parser.parse_args()
    
    if args.version:
        print(f"HealthBot v{VERSION}")
        return
    
    if args.config:
        interactive_setup()
    elif args.daemon:
        daemon_mode()
    else:
        run_once()


if __name__ == "__main__":
    main()
