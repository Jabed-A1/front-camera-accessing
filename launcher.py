import subprocess
import sys
import shutil
import time
import re
import json
import os

CFG = "config.json"

def banner():
    print("""
===================================
        CAMCAP v4 Launcher
       Made by Jabed Alam
 https://github.com/Jabed-A1
===================================
""")

def load_cfg():
    if not os.path.exists(CFG):
        with open(CFG, "w") as f:
            json.dump({
                "video_url": "https://www.youtube.com/watch?v=S3mkmh18Zu0",
                "photo_dir": "photos",
                "recaptcha": False
            }, f, indent=2)
    with open(CFG) as f:
        return json.load(f)

def save_cfg(cfg):
    with open(CFG, "w") as f:
        json.dump(cfg, f, indent=2)

def start():
    # Start Flask FIRST
    print("[*] Starting Flask server...")
    flask = subprocess.Popen(
        [sys.executable, "app.py"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    time.sleep(3)  # give Flask time to bind port

    # Start Cloudflare Tunnel
    if not shutil.which("cloudflared"):
        print("[!] cloudflared not found")
        return

    print("[*] Cloudflare Tunnel starting...")

    cf = subprocess.Popen(
        ["cloudflared", "tunnel", "--url", "http://127.0.0.1:5000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    # Read output and extract public URL
    for line in cf.stdout:
        print(line.strip())
        match = re.search(r"https://[a-z0-9.-]+\.trycloudflare\.com", line)
        if match:
            print("\n[✓] Public URL:")
            print(match.group(0))
            print()
            break

def menu():
    while True:
        print("""
1) Start YouTube server
2) Start reCAPTCHA server
3) Change YouTube video link
4) Change storage path
5) Exit
""")
        cfg = load_cfg()
        choice = input("Select: ").strip()

        if choice == "1":
            cfg["recaptcha"] = False
            save_cfg(cfg)
            start()

        elif choice == "2":
            cfg["recaptcha"] = True
            save_cfg(cfg)
            start()

        elif choice == "3":
            cfg["video_url"] = input("New YouTube URL: ").strip()
            save_cfg(cfg)

        elif choice == "4":
            cfg["photo_dir"] = input("New storage path: ").strip()
            save_cfg(cfg)

        elif choice == "5":
            print("Exiting...")
            break

        else:
            print("Invalid option")

if __name__ == "__main__":
    banner()
    menu()
