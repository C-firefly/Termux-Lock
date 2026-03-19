#!/usr/bin/env python3
import os
import sys
import json
import time
import base64
import getpass
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.align import Align

HOME = str(Path.home())
LOCK_FILE = os.path.join(HOME, ".local/bin/termux_lock/.lock_data.enc")

console = Console()
# ---------- UI ----------
BANNER = """
██╗      ██████╗  ██████╗██╗  ██╗
██║     ██╔═══██╗██╔════╝██║ ██╔╝
██║     ██║   ██║██║     █████╔╝ 
██║     ██║   ██║██║     ██╔═██╗ 
███████╗╚██████╔╝╚██████╗██║  ██╗
╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝  V 1.3
"""

def show_ui(title="LOCK CONFIGERATION"):
    os.system("clear")
    console.print(Align.center(f"[bold yellow]{BANNER}[/bold yellow]"))
    console.print(Align.center(
        Panel.fit(
            f"[bold cyan]_______[/bold cyan][bold red]{title}[/bold red][bold cyan]_______[/bold cyan]\n[bold green]Change your Termux Lock Password [/bold green]",
            border_style="bold blue"
        )
    ))
    console.rule(style="bold red")


def decrypt():
    with open(LOCK_FILE, "rb") as f:
        return json.loads(base64.b64decode(f.read()))

def encrypt_save(data):
    with open(LOCK_FILE, "wb") as f:
        f.write(base64.b64encode(json.dumps(data).encode()))

def main():
    os.system("clear")
    if not os.path.exists(LOCK_FILE):
        console.print(Align.center("[bold red]No lock setup found.[/bold red]"))
        time.sleep(2)
        return

    try:
        data = decrypt()
    except Exception as e:
        console.print(Align.center(f"[bold red]Failed to load lock data: {e}[/bold red]"))
        time.sleep(2)
        return

    # Password Prompt
    os.system("clear")
    show_ui("LOCK CONFIGERATION")
    console.print(f"\n[bold cyan]Enter Lock Password:[/bold cyan]\n", end="")
    pw = getpass.getpass("")

    if pw != data["password"]:
        console.print(Align.center(f"[bold red]\n\n\nAccess Denied![/bold red]"))
        time.sleep(3)
        return

    # Menu Loop
    while True:
        os.system("clear")
        show_ui("LOCK CONFIGERATION")

        console.rule("[bold blue]Lock Manager[/bold blue]")
        console.print("[bold cyan]1. Reset Password[/bold cyan]")
        console.print("[bold cyan]2. Remove Lock[/bold cyan]")
        console.print("[bold cyan]3. Exit[/bold cyan]")

        console.print(f"[bold yellow]\n\nSelect:[/bold yellow] ", end="")
        choice = input().strip()

        if choice == "1":
            console.print("[bold cyan]New Password:[/bold cyan] ", end="")
            new1 = getpass.getpass("")

            console.print("[bold cyan]Confirm:[/bold cyan] ", end="")
            new2 = getpass.getpass("")

            if new1 == new2 and new1:
                data["password"] = new1
                encrypt_save(data)
                console.print("[bold green]\n\n✓ Password Updated![/bold green]")
                time.sleep(2)
                sys.exit()
            else:
                console.print(Align.center("[bold red]\nPassword Mismatch or Empty![/bold red]"))
                time.sleep(2)

        elif choice == "2":
            try:
                os.remove(LOCK_FILE)
                os.system("clear")
                console.print(Align.center("[bold red]\n\nLock Removed![/bold red]"))
                time.sleep(2)
                console.print(Align.center("[bold green]\nRe-enable using setup-lock.py[/bold green]"))
                time.sleep(3)
                sys.exit()
            except FileNotFoundError:
                console.print("[bold red]Lock file already removed![/bold red]")

        elif choice == "3":
            console.print("[bold yellow]Exiting Lock Manager...[/bold yellow]")
            time.sleep(1)
            break

        else:
            console.print("[bold red]Invalid choice![/bold red]")
            time.sleep(2)

if __name__ == "__main__":
    main()
