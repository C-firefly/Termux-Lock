#!/usr/bin/env python3
import os
import json
import base64
import time
import getpass
import signal
import subprocess
import shutil
from pathlib import Path

signal.signal(signal.SIGINT, lambda x,y: None)

HOME = str(Path.home())
LOCK_FILE = os.path.join(HOME, ".local/bin/termux_lock/.lock_data.enc")

from rich.console import Console
from rich.panel import Panel
from rich.align import Align

console = Console()

BANNER = """
██╗      ██████╗  ██████╗██╗  ██╗
██║     ██╔═══██╗██╔════╝██║ ██╔╝
██║     ██║   ██║██║     █████╔╝ 
██║     ██║   ██║██║     ██╔═██╗ 
███████╗╚██████╔╝╚██████╗██║  ██╗
╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝
"""

def show_ui(data):
    os.system("clear")
    console.print(Align.center(f"[bold red]{BANNER}"))
    console.print(Align.center(
        Panel.fit(
            f"[bold cyan]______[/bold cyan][bold red]TERMUX-LOCK[/bold red][bold cyan]______[/bold cyan]\n[bold blue]User: __[/bold blue][bold green]{data['username']}[/bold green][bold blue]__[/bold blue]",
            border_style="bold yellow"
        )
    ))
    console.rule(style="bold blue")

def decrypt():
    with open(LOCK_FILE, "rb") as f:
        return json.loads(base64.b64decode(f.read()))

def encrypt_save(data):
    with open(LOCK_FILE, "wb") as f:
        f.write(base64.b64encode(json.dumps(data).encode()))

def recover_attempt(data):
    now = time.time()
    if data["attempts"] < 5:
        if now - data["last_fail"] >= 300 and data["recover_flag"] == 0:
            data["attempts"] += 1
            data["recover_flag"] = 1
            encrypt_save(data)
    return data
#______Fingerprint 

def fingerprint_auth():
    try:
        result = subprocess.run(
            ["termux-fingerprint"],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return False

        data = json.loads(result.stdout)

        # ✅ Correct check
        return data.get("auth_result") == "AUTH_RESULT_SUCCESS"

    except Exception:
        return False

def is_biometric_available():
    try:
        result = subprocess.run(
            ["termux-fingerprint"],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return False

        data = json.loads(result.stdout)

        # ✅ check enrolled fingerprints
        return data.get("has_fingerprints", False)

    except:
        return False


def main():
    if not os.path.exists(LOCK_FILE):
        return

    while True:
        data = decrypt()
        data = recover_attempt(data)

        show_ui(data)
        console.print(Align.center(f"[bold yellow]Attempts Left: {data['attempts']}[/bold yellow]\n"))

        # 🔒 Lock system
        if data["attempts"] <= 0:
            console.print(Align.center("[bold red]Locked. Wait 5 minutes for recovery.[/bold red]"))
            time.sleep(3)
            os.system("cmatrix -L")
            continue

        success = False

        # ---------- BIOMETRIC CHECK ----------
        if data.get("use_fingerprint", True) and is_biometric_available():
            max_try = 3

            for attempt in range(max_try):
                console.print(Align.center(f"[bold cyan]Scan Fingerprint... ({attempt+1}/{max_try})[/bold cyan]"))
                time.sleep(0.5)

                if fingerprint_auth():
                    success = True
                    break
                else:
                    if attempt == max_try - 2:
                        console.print(Align.center("[bold red]Last Attempt![/bold red]"))
                    else:
                        console.print(Align.center("[bold yellow]Fingerprint Failed! Try again...[/bold yellow]"))
                    time.sleep(1)
        else:
            console.print(Align.center("[bold yellow]Fingerprint not available / disabled. Using password...[/bold yellow]"))
            time.sleep(1)

        # ✅ Fingerprint success
        if success:
            data["attempts"] = 5
            data["recover_flag"] = 0
            encrypt_save(data)

            console.print(Align.center("[bold green]Fingerprint Verified! Access Granted![/bold green]"))
            time.sleep(1)
            break

        # ---------- PASSWORD FALLBACK ----------
        console.print("[bold cyan]Enter Password:[/bold cyan] ", end="")
        pw = getpass.getpass("")

        if pw == data["password"]:
            data["attempts"] = 5
            data["recover_flag"] = 0
            encrypt_save(data)

            console.print("[bold green]Access Granted![/bold green]")
            time.sleep(1)
            break

        else:
            data["attempts"] = max(0, data["attempts"] - 1)
            data["last_fail"] = time.time()
            data["recover_flag"] = 0
            encrypt_save(data)

            console.print("[bold red]Wrong Password![/bold red]")
            time.sleep(0.5)




if __name__ == "__main__":
    main()