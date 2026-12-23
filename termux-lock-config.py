#!/usr/bin/env python3

import os
import sys
import json
import time
import base64
import getpass
import subprocess
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.align import Align

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lock_fingerprint import detect_fingerprint


# ============================================================
# PATH
# ============================================================

HOME = str(Path.home())

LOCK_FILE = os.path.join(
    HOME,
    ".local/bin/termux_lock/.lock_data.enc"
)


# ============================================================
# RICH
# ============================================================

console = Console()


# ============================================================
# UI
# ============================================================

BANNER = """
██╗      ██████╗  ██████╗██╗  ██╗
██║     ██╔═══██╗██╔════╝██║ ██╔╝
██║     ██║   ██║██║     █████╔╝
██║     ██║   ██║██║     ██╔═██╗
███████╗╚██████╔╝╚██████╗██║  ██╗
╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝  V 1.5
"""


def show_ui(title="LOCK CONFIGURATION"):

    os.system("clear")

    console.print(
        Align.center(
            f"[bold yellow]{BANNER}[/bold yellow]"
        )
    )

    console.print(
        Align.center(
            Panel.fit(
                f"[bold cyan]_______[/bold cyan]"
                f"[bold red]{title}[/bold red]"
                f"[bold cyan]_______[/bold cyan]\n"
                f"[bold green]"
                f"Manage your Termux Lock"
                f"[/bold green]",
                border_style="bold blue"
            )
        )
    )

    console.rule(style="bold red")


# ============================================================
# ENCRYPT / DECRYPT
# ============================================================

def decrypt():

    with open(LOCK_FILE, "rb") as f:

        return json.loads(
            base64.b64decode(
                f.read()
            )
        )


def encrypt_save(data):

    with open(LOCK_FILE, "wb") as f:

        f.write(
            base64.b64encode(
                json.dumps(
                    data,
                    indent=4
                ).encode()
            )
        )


# ============================================================
# SHOW FINGERPRINT STATUS
# ============================================================

def show_fingerprint_status(data):

    console.print()

    console.rule(
        "[bold blue]Fingerprint Status[/bold blue]"
    )

    supported = data.get(
        "fingerprint_supported",
        False
    )

    working = data.get(
        "fingerprint_working",
        False
    )

    enrolled = data.get(
        "fingerprint_enrolled",
        False
    )

    enabled = data.get(
        "use_fingerprint",
        False
    )

    # --------------------------------------------------------
    # Supported
    # --------------------------------------------------------

    if supported:

        console.print(
            "[bold green]"
            "✓ Fingerprint Hardware : Available"
            "[/bold green]"
        )

    else:

        console.print(
            "[bold red]"
            "✗ Fingerprint Hardware : Not Available"
            "[/bold red]"
        )

    # --------------------------------------------------------
    # Working
    # --------------------------------------------------------

    if working:

        console.print(
            "[bold green]"
            "✓ Fingerprint API      : Working"
            "[/bold green]"
        )

    else:

        console.print(
            "[bold red]"
            "✗ Fingerprint API      : Not Working"
            "[/bold red]"
        )

    # --------------------------------------------------------
    # Enrolled
    # --------------------------------------------------------

    if enrolled:

        console.print(
            "[bold green]"
            "✓ Fingerprint Enrolled : Yes"
            "[/bold green]"
        )

    else:

        console.print(
            "[bold yellow]"
            "✗ Fingerprint Enrolled : No"
            "[/bold yellow]"
        )

    # --------------------------------------------------------
    # User preference
    # --------------------------------------------------------

    if enabled:

        console.print(
            "[bold green]"
            "✓ Fingerprint Unlock   : Enabled"
            "[/bold green]"
        )

    else:

        console.print(
            "[bold yellow]"
            "✗ Fingerprint Unlock   : Disabled"
            "[/bold yellow]"
        )


# ============================================================
# REFRESH FINGERPRINT
# ============================================================

def _apply_fingerprint_result(data, fingerprint):

    data["fingerprint_supported"] = fingerprint["fingerprint_supported"]
    data["fingerprint_working"] = fingerprint["fingerprint_working"]
    data["fingerprint_enrolled"] = fingerprint["fingerprint_enrolled"]

    # Automatically disable if fingerprint is unavailable
    if not (
        data["fingerprint_supported"]
        and data["fingerprint_working"]
        and data["fingerprint_enrolled"]
    ):
        data["use_fingerprint"] = False


def refresh_fingerprint(data):

    os.system("clear")

    show_ui(
        "FINGERPRINT REFRESH"
    )

    console.print(
        Align.center(
            "[bold cyan]"
            "Checking fingerprint status..."
            "[/bold cyan]"
        )
    )

    console.print(
        Align.center(
            "[bold yellow]"
            "Touch the sensor when the prompt appears."
            "[/bold yellow]"
        )
    )

    fingerprint = detect_fingerprint(
        "Touch the sensor to refresh fingerprint status"
    )

    # An inconclusive result (timeout, busy sensor) says nothing
    # reliable, so the saved status is left untouched.
    if fingerprint["conclusive"]:

        _apply_fingerprint_result(data, fingerprint)

        encrypt_save(data)

    show_fingerprint_status(data)

    console.print()

    if fingerprint["conclusive"]:

        console.print(
            "[bold green]"
            "✓ Fingerprint status updated."
            "[/bold green]"
        )

    else:

        console.print(
            "[bold yellow]"
            f"{fingerprint['message']}\n"
            "Saved status was not changed."
            "[/bold yellow]"
        )

    time.sleep(3)


# ============================================================
# ENABLE FINGERPRINT
# ============================================================

def enable_fingerprint(data):

    os.system("clear")

    show_ui(
        "ENABLE FINGERPRINT"
    )

    console.print(
        Align.center(
            "[bold cyan]"
            "Touch the sensor to verify it works..."
            "[/bold cyan]"
        )
    )

    fingerprint = None

    # A wrong finger gets one more chance
    for _ in range(2):

        fingerprint = detect_fingerprint(
            "Touch the sensor to enable fingerprint unlock"
        )

        if fingerprint["status"] != "failed":
            break

    if fingerprint["conclusive"]:
        _apply_fingerprint_result(data, fingerprint)

    console.print()

    if fingerprint["verified"]:

        data["use_fingerprint"] = True

        encrypt_save(data)

        console.print(
            Align.center(
                "[bold green]"
                "✓ Fingerprint unlock enabled!"
                "[/bold green]"
            )
        )

    else:

        data["use_fingerprint"] = False

        encrypt_save(data)

        console.print(
            Align.center(
                "[bold red]"
                f"{fingerprint['message']}\n"
                "Fingerprint unlock was NOT enabled."
                "[/bold red]"
            )
        )

    time.sleep(3)


# ============================================================
# DISABLE FINGERPRINT
# ============================================================

def disable_fingerprint(data):

    os.system("clear")

    show_ui(
        "DISABLE FINGERPRINT"
    )

    data["use_fingerprint"] = False

    encrypt_save(data)

    console.print(
        Align.center(
            "[bold yellow]"
            "Fingerprint unlock disabled."
            "[/bold yellow]"
        )
    )

    time.sleep(3)


# ============================================================
# RESET PASSWORD
# ============================================================

def reset_password(data):

    os.system("clear")

    show_ui(
        "RESET PASSWORD"
    )

    while True:

        console.print(
            "[bold cyan]"
            "New Password:[/bold cyan] ",
            end=""
        )

        new1 = getpass.getpass("")

        console.print(
            "[bold cyan]"
            "Confirm Password:[/bold cyan] ",
            end=""
        )

        new2 = getpass.getpass("")

        if not new1:

            console.print(
                "[bold red]"
                "\nPassword cannot be empty!"
                "[/bold red]"
            )

            time.sleep(2)

            continue

        if len(new1) < 4:

            console.print(
                "[bold red]"
                "\nMinimum 4 characters required!"
                "[/bold red]"
            )

            time.sleep(2)

            continue

        if new1 != new2:

            console.print(
                "[bold red]"
                "\nPassword mismatch!"
                "[/bold red]"
            )

            time.sleep(2)

            continue

        break

    data["password"] = new1

    encrypt_save(data)

    console.print(
        "\n[bold green]"
        "✓ Password updated successfully!"
        "[/bold green]"
    )

    time.sleep(3)


# ============================================================
# REMOVE LOCK
# ============================================================

def remove_lock():

    os.system("clear")

    show_ui(
        "REMOVE LOCK"
    )

    console.print(
        "[bold red]"
        "WARNING: This will disable Termux Lock."
        "[/bold red]"
    )

    console.print()

    console.print(
        "[bold cyan]"
        "Type YES to continue: "
        "[/bold cyan]",
        end=""
    )

    choice = input().strip()

    if choice != "YES":

        console.print(
            "\n[bold yellow]"
            "Operation cancelled."
            "[/bold yellow]"
        )

        time.sleep(2)

        return False

    try:

        os.remove(LOCK_FILE)

        os.system("clear")

        console.print(
            Align.center(
                "[bold green]"
                "✓ Lock Removed!"
                "[/bold green]"
            )
        )

        console.print()

        console.print(
            Align.center(
                "[bold cyan]"
                "You can re-enable it using:"
                "[/bold cyan]"
            )
        )

        console.print(
            Align.center(
                "[bold yellow]"
                "Lock"
                "[/bold yellow]"
            )
        )

        time.sleep(3)

        return True

    except FileNotFoundError:

        console.print(
            "[bold red]"
            "Lock file already removed!"
            "[/bold red]"
        )

        time.sleep(2)

        return True


# ============================================================
# MAIN
# ============================================================

def main():

    os.system("clear")

    # --------------------------------------------------------
    # Lock file check
    # --------------------------------------------------------

    if not os.path.exists(LOCK_FILE):

        console.print(
            Align.center(
                "[bold red]"
                "No lock setup found."
                "[/bold red]"
            )
        )

        time.sleep(2)

        return

    # --------------------------------------------------------
    # Load lock data
    # --------------------------------------------------------

    try:

        data = decrypt()

    except Exception as e:

        console.print(
            Align.center(
                "[bold red]"
                f"Failed to load lock data: {e}"
                "[/bold red]"
            )
        )

        time.sleep(3)

        return

    # --------------------------------------------------------
    # Compatibility for old lock data
    # --------------------------------------------------------

    data.setdefault(
        "fingerprint_supported",
        False
    )

    data.setdefault(
        "fingerprint_working",
        False
    )

    data.setdefault(
        "fingerprint_enrolled",
        False
    )

    data.setdefault(
        "use_fingerprint",
        False
    )

    encrypt_save(data)

    # --------------------------------------------------------
    # Password authentication
    # --------------------------------------------------------

    show_ui(
        "LOCK CONFIGURATION"
    )

    console.print(
        "\n[bold cyan]"
        "Enter Lock Password:"
        "[/bold cyan]\n",
        end=""
    )

    pw = getpass.getpass("")

    if pw != data.get("password"):

        console.print(
            Align.center(
                "[bold red]"
                "\nAccess Denied!"
                "[/bold red]"
            )
        )

        time.sleep(3)

        return

    # ========================================================
    # MENU
    # ========================================================

    while True:

        os.system("clear")

        show_ui(
            "LOCK CONFIGURATION"
        )

        # ----------------------------------------------------
        # Current status
        # ----------------------------------------------------

        console.print(
            f"[bold green]"
            f"User: {data.get('username', 'Unknown')}"
            f"[/bold green]"
        )

        show_fingerprint_status(data)

        console.print()

        # ----------------------------------------------------
        # Menu
        # ----------------------------------------------------

        console.rule(
            "[bold blue]Lock Manager[/bold blue]"
        )

        console.print(
            "[bold cyan]"
            "1. Reset Password"
            "[/bold cyan]"
        )

        console.print(
            "[bold cyan]"
            "2. Enable Fingerprint"
            "[/bold cyan]"
        )

        console.print(
            "[bold cyan]"
            "3. Disable Fingerprint"
            "[/bold cyan]"
        )

        console.print(
            "[bold cyan]"
            "4. Refresh Fingerprint Status"
            "[/bold cyan]"
        )

        console.print(
            "[bold cyan]"
            "5. Remove Lock"
            "[/bold cyan]"
        )

        console.print(
            "[bold cyan]"
            "6. Exit"
            "[/bold cyan]"
        )

        # ----------------------------------------------------
        # Choice
        # ----------------------------------------------------

        console.print(
            "\n[bold yellow]Select:[/bold yellow] ",
            end=""
        )

        choice = input().strip()

        # ----------------------------------------------------
        # Reset Password
        # ----------------------------------------------------

        if choice == "1":

            reset_password(data)

        # ----------------------------------------------------
        # Enable Fingerprint
        # ----------------------------------------------------

        elif choice == "2":

            enable_fingerprint(data)

        # ----------------------------------------------------
        # Disable Fingerprint
        # ----------------------------------------------------

        elif choice == "3":

            disable_fingerprint(data)

        # ----------------------------------------------------
        # Refresh Fingerprint
        # ----------------------------------------------------

        elif choice == "4":

            refresh_fingerprint(data)

        # ----------------------------------------------------
        # Remove Lock
        # ----------------------------------------------------

        elif choice == "5":

            removed = remove_lock()

            if removed:

                break

        # ----------------------------------------------------
        # Exit
        # ----------------------------------------------------

        elif choice == "6":

            console.print(
                "[bold yellow]"
                "Exiting Lock Manager..."
                "[/bold yellow]"
            )

            time.sleep(1)

            break

        # ----------------------------------------------------
        # Invalid choice
        # ----------------------------------------------------

        else:

            console.print(
                "[bold red]"
                "Invalid choice!"
                "[/bold red]"
            )

            time.sleep(2)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()