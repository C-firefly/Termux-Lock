#!/usr/bin/env python3

import os
import json
import base64
import time
import getpass
import signal
import subprocess
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.align import Align


# ============================================================
# STOP CTRL+C
# ============================================================

signal.signal(signal.SIGINT, lambda x, y: None)
signal.signal(signal.SIGTSTP, signal.SIG_IGN)


# ============================================================
# PATH
# ============================================================

HOME = str(Path.home())

LOCK_FILE = os.path.join(
    HOME,
    ".local",
    "bin",
    "termux_lock",
    ".lock_data.enc"
)


# ============================================================
# UI
# ============================================================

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

    console.print(
        Align.center(
            f"[bold red]{BANNER}[/bold red]"
        )
    )

    console.print(
        Align.center(
            Panel.fit(
                f"[bold cyan]______[/bold cyan]"
                f"[bold red]TERMUX-LOCK[/bold red]"
                f"[bold cyan]______[/bold cyan]\n"
                f"[bold blue]User: __[/bold blue]"
                f"[bold green]{data['username']}[/bold green]"
                f"[bold blue]__[/bold blue]",
                border_style="bold yellow"
            )
        )
    )

    console.rule(style="bold blue")


# ============================================================
# DATA
# ============================================================

def decrypt():

    with open(LOCK_FILE, "rb") as f:
        return json.loads(
            base64.b64decode(f.read())
        )


def encrypt_save(data):

    with open(LOCK_FILE, "wb") as f:

        f.write(
            base64.b64encode(
                json.dumps(data).encode()
            )
        )


# ============================================================
# RECOVERY
# ============================================================

def recover_attempt(data):

    """
    Recover attempts after 5 minutes.

    If attempts are below 5 and 5 minutes have passed
    since the last failed password attempt, restore
    the attempts back to 5.

    This prevents the old one-attempt-per-5-minutes behavior.
    """

    if data.get("attempts", 0) >= 5:
        return data

    last_fail = data.get("last_fail", 0)

    if last_fail <= 0:
        return data

    now = time.time()

    if now - last_fail >= 300:

        data["attempts"] = 5
        data["last_fail"] = 0
        data["recover_flag"] = 0

        encrypt_save(data)

    return data


# ============================================================
# FINGERPRINT AUTHENTICATION
# ============================================================

def fingerprint_auth():

    try:

        result = subprocess.run(
            ["termux-fingerprint"],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            return False

        data = json.loads(
            result.stdout.strip()
        )

        return (
            data.get("auth_result")
            == "AUTH_RESULT_SUCCESS"
        )

    except (
        subprocess.TimeoutExpired,
        FileNotFoundError,
        json.JSONDecodeError,
        OSError
    ):

        return False


# ============================================================
# FINGERPRINT CONFIG CHECK
# ============================================================

def fingerprint_enabled(data):

    return (
        data.get("fingerprint_supported", False)
        and
        data.get("fingerprint_working", False)
        and
        data.get("fingerprint_enrolled", False)
        and
        data.get("use_fingerprint", False)
    )


# ============================================================
# SUCCESS
# ============================================================

def unlock_success(data, method):

    data["attempts"] = 5
    data["last_fail"] = 0
    data["recover_flag"] = 0

    encrypt_save(data)

    if method == "fingerprint":

        console.print(
            Align.center(
                "[bold green]"
                "Fingerprint Verified! "
                "Access Granted!"
                "[/bold green]"
            )
        )

    else:

        console.print(
            "[bold green]Access Granted![/bold green]"
        )

    time.sleep(1)


# ============================================================
# LOCKED STATE
# ============================================================

def locked_screen(data):

    """
    Display locked screen until recovery time expires.

    The old version continuously launched cmatrix without
    actually waiting for the 5-minute recovery period.
    """

    while True:

        data = decrypt()

        data = recover_attempt(data)

        if data["attempts"] > 0:
            return data

        os.system("clear")

        show_ui(data)

        console.print(
            Align.center(
                "[bold red]"
                "╔══════════════════════════════╗\n"
                "║       TERMUX LOCKED          ║\n"
                "║                              ║\n"
                "║ Recovery available in 5 min  ║\n"
                "╚══════════════════════════════╝"
                "[/bold red]"
            )
        )

        # Countdown until recovery (no cmatrix: killing it can
        # leave the terminal broken)
        while True:

            left = int(300 - (time.time() - data.get("last_fail", 0)))

            if left <= 0:
                break

            print(f"\rTry again in {left // 60}:{left % 60:02d} ",
                  end="", flush=True)

            time.sleep(1)


# ============================================================
# MAIN
# ============================================================

def main():

    if not os.path.exists(LOCK_FILE):
        return

    while True:

        # ----------------------------------------------------
        # Load data
        # ----------------------------------------------------

        try:

            data = decrypt()

        except Exception:

            os.system("clear")

            console.print(
                Align.center(
                    "[bold red]"
                    "Unable to read Termux Lock data."
                    "[/bold red]"
                )
            )

            time.sleep(3)
            return

        # ----------------------------------------------------
        # Recovery
        # ----------------------------------------------------

        data = recover_attempt(data)

        # ----------------------------------------------------
        # Locked
        # ----------------------------------------------------

        if data["attempts"] <= 0:

            data = locked_screen(data)

            continue

        # ----------------------------------------------------
        # UI
        # ----------------------------------------------------

        show_ui(data)

        console.print(
            Align.center(
                f"[bold yellow]"
                f"Attempts Left: {data['attempts']}"
                f"[/bold yellow]\n"
            )
        )

        # ----------------------------------------------------
        # Fingerprint
        # ----------------------------------------------------
        # ============================================================
        # FINGERPRINT AUTHENTICATION
        # ============================================================
        
        success = False
        
        if fingerprint_enabled(data):
        
            console.print(
                Align.center(
                    "[bold cyan]"
                    "Scan Fingerprint..."
                    "[/bold cyan]"
                )
            )
        
            time.sleep(0.5)
        
            # --------------------------------------------------------
            # IMPORTANT:
            # termux-fingerprint is called ONLY ONCE
            # --------------------------------------------------------
        
            if fingerprint_auth():
        
                success = True
        
                data["attempts"] = 5
                data["last_fail"] = 0
                data["recover_flag"] = 0
        
                encrypt_save(data)
        
                console.print(
                    Align.center(
                        "[bold green]"
                        "Fingerprint Verified! "
                        "Access Granted!"
                        "[/bold green]"
                    )
                )
        
                time.sleep(1)
        
                break
        
            else:
        
                console.print(
                    Align.center(
                        "[bold yellow]"
                        "Fingerprint Failed!"
                        "[/bold yellow]"
                    )
                )
        
                time.sleep(1)
        
        else:
        
            console.print(
                Align.center(
                    "[bold yellow]"
                    "Fingerprint unavailable / disabled."
                    "[/bold yellow]"
                )
            )
        
            time.sleep(0.7)
        
        
        # ============================================================
        # PASSWORD FALLBACK
        # ============================================================
        
        console.print(
            "[bold cyan]Enter Password:[/bold cyan] ",
            end=""
        )
        
        pw = getpass.getpass("")
        
        if pw == data["password"]:
        
            data["attempts"] = 5
            data["last_fail"] = 0
            data["recover_flag"] = 0
        
            encrypt_save(data)
        
            console.print(
                "[bold green]"
                "Access Granted!"
                "[/bold green]"
            )
        
            time.sleep(1)
        
            break
        
        else:
        
            data["attempts"] = max(
                0,
                data["attempts"] - 1
            )
        
            data["last_fail"] = time.time()
            data["recover_flag"] = 0
        
            encrypt_save(data)
        
            console.print(
                "[bold red]"
                "Wrong Password!"
                "[/bold red]"
            )
        
            time.sleep(1)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()