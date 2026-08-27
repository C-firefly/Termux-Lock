#!/usr/bin/env python3

import os
import shutil
import subprocess
import json
import base64
import getpass
import time
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.align import Align


# ============================================================
# PATH CONFIGURATION
# ============================================================

HOME = str(Path.home())

Z_PROFILE = os.path.join(HOME, ".zprofile")
BASH = os.path.join(HOME, ".bashrc")

MY_BIN = os.path.join(HOME, ".my_bin")
T_LOCK = os.path.join(MY_BIN, "LOCK")

LOCAL_BIN = os.path.join(HOME, ".local", "bin", "termux_lock")
LOCK_FILE = os.path.join(LOCAL_BIN, ".lock_data.enc")

USER_DATA = os.path.join(MY_BIN, "User")
U_NAME = os.path.join(USER_DATA, "user_info.json")


# Files used by the lock system
FILES = [
    "termux-lock.py",
    "termux-lock-config.py",
    "setup-lock.py"
]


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
╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝  V 1.5
"""


def show_ui(title="LOCK SYSTEM"):
    os.system("clear")

    console.print(
        Align.center(
            f"[bold green]{BANNER}[/bold green]"
        )
    )

    console.print(
        Align.center(
            Panel.fit(
                f"[bold cyan]_____{title}_____[/bold cyan]\n"
                "[bold green]Protect your Termux [/bold green]",
                border_style="bold red"
            )
        )
    )

    console.rule(style="bold blue")


# ============================================================
# DIRECTORY SETUP
# ============================================================

def make_dirs():
    os.makedirs(MY_BIN, exist_ok=True)
    os.makedirs(T_LOCK, exist_ok=True)
    os.makedirs(LOCAL_BIN, exist_ok=True)


# ============================================================
# FILE MOVEMENT
# ============================================================

def copy_files():
    current = os.getcwd()

    for file in FILES:
        src = os.path.join(current, file)
        dst = os.path.join(T_LOCK, file)

        if not os.path.exists(src):
            console.print(
                f"[bold yellow]Not found:[/bold yellow] {file}"
            )
            continue

        shutil.copy2(src, dst)

        console.print(
            f"[bold green]Copied:[/bold green] {file}"
        )


# ============================================================
# EXECUTABLE PERMISSION
# ============================================================

def make_exec():

    for file in FILES:

        path = os.path.join(T_LOCK, file)

        if os.path.exists(path):
            os.chmod(path, 0o755)


# ============================================================
# AUTOSTART
# ============================================================

def inject_autostart():

    zshrc = os.path.join(HOME, ".zshrc")
    zprofile = os.path.join(HOME, ".zprofile")
    bashrc = os.path.join(HOME, ".bashrc")
    bash_profile = os.path.join(HOME, ".bash_profile")

    # --------------------------------------------------------
    # Detect active shell configuration
    # --------------------------------------------------------

    if os.path.exists(zshrc):
        rc = zshrc

    elif os.path.exists(zprofile):
        rc = zprofile

    elif os.path.exists(bashrc):
        rc = bashrc

    elif os.path.exists(bash_profile):
        rc = bash_profile

    else:
        # If nothing exists, create .zshrc when zsh is active
        shell = os.environ.get("SHELL", "")

        if shell.endswith("/zsh"):
            rc = zshrc
        else:
            rc = bashrc

        open(rc, "a").close()

    # --------------------------------------------------------
    # Autostart block
    # --------------------------------------------------------

    block = """
# --- TERMUX LOCK ---
if [ -f ~/.my_bin/LOCK/termux-lock.py ]; then
    python ~/.my_bin/LOCK/termux-lock.py
fi
# --- END TERMUX LOCK ---
"""

    # --------------------------------------------------------
    # Read existing config
    # --------------------------------------------------------

    with open(rc, "r") as f:
        content = f.read()

    # --------------------------------------------------------
    # Prevent duplicate installation
    # --------------------------------------------------------

    if "# --- TERMUX LOCK ---" in content:

        console.print(
            f"[bold yellow]"
            f"Termux Lock autostart already configured in: {rc}"
            f"[/bold yellow]"
        )

        return

    # --------------------------------------------------------
    # Add autostart
    # --------------------------------------------------------

    with open(rc, "a") as f:
        f.write("\n" + block)

    console.print(
        f"[bold green]"
        f"Autostart added to: {rc}"
        f"[/bold green]"
    )


# ============================================================
# SIMPLE DATA ENCODING
# ============================================================

def encrypt(data):
    """
    Current system uses Base64 encoding.

    This is kept compatible with the existing lock system.
    """

    return base64.b64encode(
        json.dumps(data).encode()
    )


# ============================================================
# USERNAME
# ============================================================

def set_username():

    # --------------------------------------------------------
    # Existing user_info.json
    # --------------------------------------------------------

    if os.path.exists(U_NAME):

        try:

            with open(U_NAME, "r") as f:
                user_data = json.load(f)

            # Existing structure:
            #
            # {
            #     "name": "name",
            #     "title": "",
            #     "device_name": "k"
            # }

            usr = user_data.get("name", "").strip()

            if usr:
                console.print(
                    f"[bold green]Username found:[/bold green] {usr}"
                )
                return usr

        except (json.JSONDecodeError, OSError):

            console.print(
                "[bold yellow]Unable to read user_info.json.[/bold yellow]"
            )

    # --------------------------------------------------------
    # Manual username
    # --------------------------------------------------------

    console.print(
        "[bold cyan]Enter Username:[/bold cyan] ",
        end=""
    )

    usr = input("").strip()

    while not usr:

        console.print(
            "[bold red]Username cannot be empty.[/bold red]"
        )

        console.print(
            "[bold cyan]Enter Username:[/bold cyan] ",
            end=""
        )

        usr = input("").strip()

    return usr

# ============================================================
# FINGERPRINT DETECTION
# ============================================================

def detect_fingerprint():
    """
    Detect fingerprint hardware and enrolled fingerprint.

    termux-fingerprint command existing থাকলেই supported=True
    হবে না। Actual output/error check করা হবে.
    """

    result_data = {
        "fingerprint_supported": False,
        "fingerprint_working": False,
        "fingerprint_enrolled": False,
        "use_fingerprint": False
    }

    try:
        result = subprocess.run(
            ["termux-fingerprint"],
            capture_output=True,
            text=True,
            timeout=15
        )

        output = result.stdout.strip()

        if not output:
            return result_data

        data = json.loads(output)

        errors = data.get("errors", [])

        # ----------------------------------------------------
        # No fingerprint hardware
        # ----------------------------------------------------

        if "ERROR_NO_HARDWARE" in errors:
            return result_data

        # ----------------------------------------------------
        # Hardware exists
        # ----------------------------------------------------

        result_data["fingerprint_supported"] = True

        # ----------------------------------------------------
        # Check enrolled fingerprint
        # ----------------------------------------------------

        if "ERROR_NO_ENROLLED_FINGERPRINTS" in errors:

            result_data["fingerprint_enrolled"] = False

        else:

            result_data["fingerprint_enrolled"] = True

        # ----------------------------------------------------
        # API is working if no hardware/API fatal error
        # ----------------------------------------------------

        result_data["fingerprint_working"] = True

    except (
        subprocess.TimeoutExpired,
        FileNotFoundError,
        json.JSONDecodeError,
        OSError
    ):
        pass

    return result_data


# ============================================================
# PASSWORD SETUP
# ============================================================

def setup_password():

    usr = set_username()

    while True:

        console.print(
            "[bold cyan]Set Password      :[/bold cyan] ",
            end=""
        )

        pw1 = getpass.getpass("")

        console.print(
            "[bold cyan]Confirm Password  :[/bold cyan] ",
            end=""
        )

        pw2 = getpass.getpass("")

        if pw1 != pw2:

            console.print(
                "[bold red]"
                "Password mismatch! Try again."
                "[/bold red]"
            )

            continue

        if len(pw1) < 4:

            console.print(
                "[bold red]"
                "Minimum 4 characters required."
                "[/bold red]"
            )

            continue

        break

    # --------------------------------------------------------
    # Fingerprint detection
    # --------------------------------------------------------

    console.print()

    console.rule(
        "[bold blue]Fingerprint Detection[/bold blue]"
    )

    console.print(
        "[bold cyan]"
        "Checking fingerprint support..."
        "[/bold cyan]"
    )

    fingerprint = detect_fingerprint()

    # --------------------------------------------------------
    # Show status
    # --------------------------------------------------------

    if fingerprint["fingerprint_supported"]:

        console.print(
            "[bold green]"
            "✓ Fingerprint hardware detected."
            "[/bold green]"
        )

    else:

        console.print(
            "[bold yellow]"
            "✗ Fingerprint hardware not available."
            "[/bold yellow]"
        )

    if fingerprint["fingerprint_enrolled"]:

        console.print(
            "[bold green]"
            "✓ Fingerprint enrolled."
            "[/bold green]"
        )

    elif fingerprint["fingerprint_supported"]:

        console.print(
            "[bold yellow]"
            "✗ No fingerprint enrolled."
            "[/bold yellow]"
        )

    # --------------------------------------------------------
    # Ask user only if fingerprint is actually available
    # --------------------------------------------------------

    use_fingerprint = False

    if (
        fingerprint["fingerprint_supported"]
        and
        fingerprint["fingerprint_working"]
        and
        fingerprint["fingerprint_enrolled"]
    ):

        console.print()

        console.print(
            "[bold cyan]"
            "Use fingerprint for unlocking?"
            "[/bold cyan]"
        )

        console.print(
            "[bold cyan]1.[/bold cyan] Yes"
        )

        console.print(
            "[bold cyan]2.[/bold cyan] No"
        )

        while True:

            choice = input(
                "\nSelect [1/2]: "
            ).strip()

            if choice == "1":

                use_fingerprint = True
                break

            elif choice == "2":

                use_fingerprint = False
                break

            else:

                console.print(
                    "[bold red]"
                    "Invalid choice!"
                    "[/bold red]"
                )

    # --------------------------------------------------------
    # Final data
    # --------------------------------------------------------

    data = {
        "username": usr,
        "password": pw1,

        "attempts": 5,
        "last_fail": 0,
        "recover_flag": 0,

        "fingerprint_supported":
            fingerprint["fingerprint_supported"],

        "fingerprint_working":
            fingerprint["fingerprint_working"],

        "fingerprint_enrolled":
            fingerprint["fingerprint_enrolled"],

        "use_fingerprint":
            use_fingerprint
    }

    with open(LOCK_FILE, "wb") as f:

        f.write(
            encrypt(data)
        )


# ============================================================
# EXISTING LOCK
# ============================================================

def open_config():

    os.system("clear")

    config_file = os.path.join(
        T_LOCK,
        "termux-lock-config.py"
    )

    if os.path.exists(config_file):

        subprocess.run(
            [
                sys.executable,
                config_file
            ]
        )

    else:

        console.print(
            "[bold red]Lock configuration file not found.[/bold red]"
        )

        time.sleep(2)


# ============================================================
# MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # Existing setup
    # --------------------------------------------------------

    if os.path.exists(LOCK_FILE):

        open_config()
        return

    # --------------------------------------------------------
    # New setup
    # --------------------------------------------------------

    os.system("clear")

    show_ui("LOCK SYSTEM")

    console.print(
        "[bold cyan]Preparing Termux Lock...[/bold cyan]\n"
    )

    # --------------------------------------------------------
    # Directories
    # --------------------------------------------------------

    make_dirs()

    # --------------------------------------------------------
    # Copy project files
    # --------------------------------------------------------

    copy_files()

    # --------------------------------------------------------
    # Permissions
    # --------------------------------------------------------

    make_exec()

    # --------------------------------------------------------
    # Autostart
    # --------------------------------------------------------

    inject_autostart()

    # --------------------------------------------------------
    # Password + fingerprint setup
    # --------------------------------------------------------

    setup_password()

    # --------------------------------------------------------
    # Complete
    # --------------------------------------------------------

    console.rule(style="bold blue")

    console.print(
        "[bold green]Setup Complete![/bold green]"
    )

    console.print(
        "[bold cyan]"
        "Exit and re-enter Termux to activate the lock."
        "[/bold cyan]"
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()