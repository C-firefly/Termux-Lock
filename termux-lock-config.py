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
# FINGERPRINT DETECTION
# ============================================================

def detect_fingerprint():

    result_data = {
        "fingerprint_supported": False,
        "fingerprint_working": False,
        "fingerprint_enrolled": False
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
        # Termux fingerprint API is responding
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

    time.sleep(0.5)

    fingerprint = detect_fingerprint()

    data["fingerprint_supported"] = (
        fingerprint[
            "fingerprint_supported"
        ]
    )

    data["fingerprint_working"] = (
        fingerprint[
            "fingerprint_working"
        ]
    )

    data["fingerprint_enrolled"] = (
        fingerprint[
            "fingerprint_enrolled"
        ]
    )

    # --------------------------------------------------------
    # Automatically disable if fingerprint is unavailable
    # --------------------------------------------------------

    if not (
        data["fingerprint_supported"]
        and
        data["fingerprint_working"]
        and
        data["fingerprint_enrolled"]
    ):

        data["use_fingerprint"] = False

    encrypt_save(data)

    console.print()

    show_fingerprint_status(data)

    console.print()

    console.print(
        "[bold green]"
        "✓ Fingerprint status updated."
        "[/bold green]"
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
        "[bold cyan]"
        "Checking fingerprint..."
        "[/bold cyan]"
    )

    time.sleep(0.5)

    fingerprint = detect_fingerprint()

    # --------------------------------------------------------
    # Save latest status
    # --------------------------------------------------------

    data["fingerprint_supported"] = (
        fingerprint[
            "fingerprint_supported"
        ]
    )

    data["fingerprint_working"] = (
        fingerprint[
            "fingerprint_working"
        ]
    )

    data["fingerprint_enrolled"] = (
        fingerprint[
            "fingerprint_enrolled"
        ]
    )

    # --------------------------------------------------------
    # Hardware check
    # --------------------------------------------------------

    if not fingerprint[
        "fingerprint_supported"
    ]:

        data["use_fingerprint"] = False

        encrypt_save(data)

        console.print(
            "\n[bold red]"
            "Fingerprint hardware is not available."
            "[/bold red]"
        )

        time.sleep(3)

        return

    # --------------------------------------------------------
    # Enrolled check
    # --------------------------------------------------------

    if not fingerprint[
        "fingerprint_enrolled"
    ]:

        data["use_fingerprint"] = False

        encrypt_save(data)

        console.print(
            "\n[bold yellow]"
            "No fingerprint is enrolled on this device."
            "[/bold yellow]"
        )

        time.sleep(3)

        return

    # --------------------------------------------------------
    # API check
    # --------------------------------------------------------

    if not fingerprint[
        "fingerprint_working"
    ]:

        data["use_fingerprint"] = False

        encrypt_save(data)

        console.print(
            "\n[bold red]"
            "Fingerprint service is not working."
            "[/bold red]"
        )

        time.sleep(3)

        return

    # --------------------------------------------------------
    # Enable
    # --------------------------------------------------------

    data["use_fingerprint"] = True

    encrypt_save(data)

    console.print(
        "\n[bold green]"
        "✓ Fingerprint unlock enabled!"
        "[/bold green]"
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