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

HOME = str(Path.home())
Z_Profile = os.path.join(HOME, ".zprofile")
Bash = os.path.join(HOME, ".bashrc")
MY_BIN= os.path.join(HOME, ".my_bin")
T_LOCK = os.path.join(MY_BIN, "LOCK")
LOCAL_BIN = os.path.join(HOME, ".local/bin/termux_lock")
LOCK_FILE = os.path.join(LOCAL_BIN, ".lock_data.enc")
User_data = os.path.join(MY_BIN, "User")
U_name = os.path.join(User_data, "user_info.json")

FILES = ["termux-lock.py", "termux-lock-config.py", "setup-lock.py"]

# ---------- INSTALL ----------
def Install_packages():
    try:
        from rich.console import Console
        return Console()
    except ImportError:
        print("\nInstalling required packages...\n")

        # pip install rich (visible)
        subprocess.run([sys.executable, "-m", "pip", "install", "rich"])

        # pkg install cmatrix (visible)
        subprocess.run(["pkg", "install", "-y", "cmatrix"])
        # pkg install termux-api
        subprocess.run(["pkg", "install", "termux-api"])

        from rich.console import Console
        console = Console()
        console.print("\n[bold green]All packages installed successfully![/bold green]\n")
        time.sleep(2)
        return console

console = Install_packages()

from rich.console import Console
from rich.panel import Panel
from rich.align import Align



# ---------- UI ----------
BANNER = """
██╗      ██████╗  ██████╗██╗  ██╗
██║     ██╔═══██╗██╔════╝██║ ██╔╝
██║     ██║   ██║██║     █████╔╝ 
██║     ██║   ██║██║     ██╔═██╗ 
███████╗╚██████╔╝╚██████╗██║  ██╗
╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝  V 1.3
"""

def show_ui(title="LOCK SYSTEM"):
    os.system("clear")
    console.print(Align.center(f"[bold green]{BANNER}[/bold green]"))
    console.print(Align.center(
        Panel.fit(
            f"[bold cyan]_____{title}_____[/bold cyan]\n[bold green]Protect your Termux [/bold green]",
            border_style="bold red"
        )
    ))
    console.rule(style="bold blue")

# ---------- SETUP ----------
def make_dirs():
    os.makedirs(MY_BIN, exist_ok=True)
    os.makedirs(T_LOCK, exist_ok=True)
    os.makedirs(LOCAL_BIN, exist_ok=True)

def move_files():
    current = os.getcwd()
    for file in FILES:
        src = os.path.join(current, file)
        dst = os.path.join(T_LOCK, file)
        if os.path.exists(src):
            shutil.move(src, dst)

def make_exec():
    for f in FILES:
        path = os.path.join(T_LOCK, f)
        if os.path.exists(path):
            os.chmod(path, 0o755)

def inject_autostart():
    zsh = os.path.join(HOME, ".zprofile")
    bash = os.path.join(HOME, ".bashrc")
    rc = zsh if os.path.exists(zsh) else bash

    # file না থাকলে create করবে
    if not os.path.exists(rc):
        open(rc, "w").close()

    block = """
# --- TERMUX LOCK ---
if [ -f ~/.my_bin/LOCK/termux-lock.py ]; then
    python ~/.my_bin/LOCK/termux-lock.py
fi
"""

    with open(rc, "r") as f:
        content = f.read()

    if "termux-lock.py" not in content:
        with open(rc, "a") as f:
            f.write(block)
def encrypt(data):
    return base64.b64encode(json.dumps(data).encode())

def set_username():
    if os.path.exists(U_name):
      with open(U_name, "r") as f:
        name = json.load(f)
        usr = name["username"]
    else:
      console.print(f"[bold red] Username not found!\n[/bold red] ", end="")
      console.print(f"[bold cyan]\nEnter Username:[/bold cyan] ", end="")
      usr = input("")
    return usr

def setup_password():
    usr = set_username()
    while True:
        console.print(f"[bold cyan]Set Password      :[/bold cyan] ", end="")
        pw1 = getpass.getpass("")
        console.print(f"[bold cyan]Confirm Password  :[/bold cyan] ", end="")
        pw2 = getpass.getpass("")

        if pw1 != pw2:
            console.print("[bold red]Password mismatch! Try again.[/bold red]")
            continue

        if len(pw1) < 4:
            console.print("[bold red]Minimum 4 characters required.[/bold red]")
            continue

        break  # loop থেকে বের হবে যদি সব ঠিক থাক

    data = {
        "username": usr,
        "password": pw1,
        "attempts": 5,
        "last_fail": 0,
        "recover_flag": 0
    }

    with open(LOCK_FILE, "wb") as f:
        f.write(encrypt(data))

def main():
  if os.path.exists(LOCK_FILE):
    os.system("clear")
    os.system("python ~/.my_bin/LOCK/termux-lock-config.py")
  else:
    os.system("clear")
    show_ui("LOCK SYSTEM")
    make_dirs()
    move_files()
    make_exec()
    inject_autostart()
    setup_password()

    console.rule(style="bold blue")
    console.print("[bold green]Setup Complete![/bold green]")
    console.print("[bold cyan]Exit and re-enter Termux to activate lock.[/bold cyan]")
    

if __name__ == "__main__":
    main()
