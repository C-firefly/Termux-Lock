# 🔐 Termux Lock System

<p align="center">

<img src="https://img.shields.io/badge/Platform-Termux-black?style=for-the-badge&logo=android">
<img src="https://img.shields.io/badge/Language-Python-blue?style=for-the-badge&logo=python">
<img src="https://img.shields.io/badge/Shell-Bash-green?style=for-the-badge&logo=gnubash">
<img src="https://img.shields.io/badge/Version-1.3-red?style=for-the-badge">

</p>

<p align="center">

<strong>A simple and customizable lock system for Termux.</strong>

</p>

---

## 📌 About

**Termux Lock System** is a Python-based security utility designed to protect your Termux session with a password and optional fingerprint authentication.

When Termux starts, the lock system can automatically appear before you can use the terminal.

It also provides a configuration manager where you can:

- 🔑 Change your lock password
- 👆 Enable fingerprint authentication
- 🚫 Disable fingerprint authentication
- 🔄 Refresh fingerprint status
- 🗑️ Remove the lock
- 👤 Use your existing Termux username information
- ⚡ Launch the lock manager with a simple `Lock` command

The system is designed to work with **Oh My Zsh, Zsh, Bash and Powerlevel10k** without requiring changes to your existing theme configuration.

---

# ✨ Features

### 🔐 Password Protection

Protect your Termux session with a custom password.

Password requirements:

- Minimum 4 characters
- Password confirmation during setup
- Password can be changed later
- Password fallback is available when fingerprint authentication fails

---

### 👆 Fingerprint Authentication

If your Android device supports fingerprint authentication, the system can detect:

```text
Fingerprint hardware
Fingerprint API status
Fingerprint enrollment
User fingerprint preference

Fingerprint authentication is only requested when:
Fingerprint hardware = available
Fingerprint API       = working
Fingerprint enrolled  = yes
User preference       = enabled
If your device does not have fingerprint hardware, the system automatically uses password authentication.
Example:
Fingerprint Hardware : Not Available
Fingerprint API      : Not Working
Fingerprint Enrolled : No
Fingerprint Unlock   : Disabled
🔄 Fingerprint Status Refresh
Fingerprint status can change after the initial setup.
For example:
Setup Lock
    ↓
No fingerprint enrolled
    ↓
User adds fingerprint from Android Settings
    ↓
Lock → Configuration
    ↓
Refresh Fingerprint Status
The system can detect the new fingerprint status without reinstalling the lock.
⚡ One-Command Lock Manager
After installation, you can access the lock system from anywhere using:
Lock
You don't need to navigate to the project directory.
The command automatically checks whether the lock has already been configured.
Lock
 │
 ├── Lock not configured
 │       ↓
 │   Setup Lock
 │
 └── Lock configured
         ↓
     Lock Configuration

🎨 Rich Terminal UI
The project uses the Python Rich library to provide:
Colored output
Panels
Borders
Status messages
Terminal banners
Better configuration interface
👤 User Information
The system can use your existing Termux user information.
If the following file already exists:
~/.my_bin/User/user_info.json
it can read the existing username instead of unnecessarily overwriting your user data.
Example:
{
    "name": "name",
    "title": "",
    "device_name": "k"
}
Your existing user information is not replaced by the lock system.
📁 Separate Installation Directory
After installation, the lock files are stored separately from the project:
~/.my_bin/LOCK/
Structure:
~/.my_bin/
└── LOCK/
    ├── setup-lock.py
    ├── termux-lock.py
    ├── termux-lock-config.py
    └── lock_fingerprint.py
The original project files remain in your project directory.
The installer uses copy instead of moving the files.
🛠️ Configuration Manager
Run:
Lock
when the lock is already configured.
You will get a configuration menu similar to:
1. Reset Password
2. Enable Fingerprint
3. Disable Fingerprint
4. Refresh Fingerprint Status
5. Remove Lock
6. Exit
📦 Requirements
The project is designed for:
Android
Termux
Python 3
Termux:API
termux-api package
Python rich package
For fingerprint authentication you also need:
Termux:API application
Android device with fingerprint hardware
At least one enrolled fingerprint
Fingerprint authentication is optional. Password authentication works without fingerprint hardware.

🚀 Installation
1. Install Termux
Install Termux from a trusted source such as F-Droid or the official Termux project.
After installing Termux, open it.
2. Update Termux
Run:
pkg update -y && pkg upgrade -y
3. Clone the Repository
Clone this repository:
git clone https://github.com/C-Firefly/Termux-Lock-System.git
Enter the project directory:
cd Termux-Lock-System
4. Run Installer
Make the installer executable:
chmod +x install.sh
Run it:
./install.sh
The installer will install the required dependencies and prepare the Termux Lock System.

🔧 Manual Installation
If you don't want to use install.sh, you can install the dependencies manually.
Install Python:
pkg install python -y
Install Termux:API package:
pkg install termux-api -y
Install required Python package:
pip install rich
Create the required directories:
mkdir -p ~/.my_bin/LOCK
mkdir -p ~/.local/bin/termux_lock
Copy the project files:
cp setup-lock.py ~/.my_bin/LOCK/
cp termux-lock.py ~/.my_bin/LOCK/
cp termux-lock-config.py ~/.my_bin/LOCK/
cp lock_fingerprint.py ~/.my_bin/LOCK/
Make them executable:
chmod +x ~/.my_bin/LOCK/*.py
🔐 Setup Lock
After installation, run:
python ~/.my_bin/LOCK/setup-lock.py
During setup you will be asked to create a password.
Example:
Set Password      :
Confirm Password  :
The system then checks fingerprint availability.
If fingerprint is available and enrolled:
Fingerprint hardware detected.
Fingerprint enrolled.

Use fingerprint for unlocking?
1. Yes
2. No
Choose:
1
to enable fingerprint authentication.

🔑 Using the Lock
After setup, close Termux and open it again.
The lock screen will appear.
Depending on your configuration, you will get either:
Scan Fingerprint...
or:
Enter Password:
If fingerprint authentication fails, password authentication can be used as fallback.
⚡ Using the Lock Command
After installation, simply type:
Lock
from anywhere.
For example:
cd ~
Lock
or:
cd /sdcard/Download
Lock
The command automatically detects whether the lock is already configured.
👆 Fingerprint Configuration
Open the configuration manager:
Lock
Then select:
2. Enable Fingerprint
or:
3. Disable Fingerprint
You can also refresh the fingerprint status:
4. Refresh Fingerprint Status

## 👆 Fingerprint (improved)

Fingerprint logic now lives in one shared file, `lock_fingerprint.py`.

- **Real verification.** `termux-fingerprint` always shows the Android
  prompt, so setup and *Enable Fingerprint* now ask you to touch the
  sensor and only enable fingerprint unlock after a successful scan.
- **Clear results.** Wrong finger, cancelled prompt, sensor lockout,
  no hardware, nothing enrolled and timeout are told apart instead of
  all being treated as "no fingerprint".
- **Timeout is not "no hardware".** If you don't touch the sensor,
  *Refresh Fingerprint Status* keeps your saved status and tells you
  nothing could be confirmed.
- **Unlock retries.** At the lock screen a wrong finger gets up to 3
  tries. Cancel, timeout or a locked sensor go straight to the password.
- **Self-correcting.** If the fingerprint was removed in Android, the lock
  stops asking until you refresh the status from `Lock`.
- **Nicer prompt.** The Android dialog shows "Termux Lock" and a short
  description (falls back automatically on older Termux:API versions).

Note: anyone whose fingerprint is enrolled in Android can unlock Termux
with it. Password fallback is always available.

📱 Fingerprint Detection
The system uses:
termux-fingerprint
to check fingerprint availability.
For example, a device without fingerprint hardware may return:
{
  "errors": [
    "ERROR_NO_HARDWARE",
    "ERROR_NO_ENROLLED_FINGERPRINTS"
  ],
  "failed_attempts": 0,
  "auth_result": "AUTH_RESULT_UNKNOWN"
}
In this case the system detects:
Fingerprint hardware : Not Available
Fingerprint enrolled : No
and will not request fingerprint authentication.

🔄 Refresh Fingerprint Status
If you add or remove fingerprints from Android Settings after installing the lock, use:
Lock
Then:
4. Refresh Fingerprint Status
This updates the saved fingerprint status.
🗑️ Remove Lock
Open:
Lock
Then select:
5. Remove Lock
The system will ask:
Type YES to continue:
Enter:
YES
The lock configuration will be removed.
To set it up again:
python ~/.my_bin/LOCK/setup-lock.py
or simply:
Lock
🔑 Reset Password
Open:
Lock
Then select:
1. Reset Password
Enter the new password twice.
Password requirements:
Minimum length: 4 characters
📂 File Structure
Project:
Termux-Lock-System/
│
├── install.sh
├── setup-lock.py
├── termux-lock.py
├── termux-lock-config.py
├── lock_fingerprint.py
└── README.md
Installed files:
~/.my_bin/
│
├── LOCK/
│   ├── setup-lock.py
│   ├── termux-lock.py
│   ├── termux-lock-config.py
│   └── lock_fingerprint.py
│
└── User/
    └── user_info.json
Lock command:
~/.local/bin/
└── Lock
Lock data:
~/.local/bin/termux_lock/
└── .lock_data.enc

🧩 Zsh / Oh My Zsh
The lock system can be integrated with Zsh.
If you use Oh My Zsh, the lock startup script can be placed inside:
~/.oh-my-zsh/custom/
For example:
~/.oh-my-zsh/custom/termux-lock.sh
Then source it from your .zshrc:
source ~/.oh-my-zsh/custom/termux-lock.sh
This allows the lock system to work alongside your existing Zsh configuration.
🎨 Powerlevel10k Compatibility
If you use Powerlevel10k, make sure the lock script runs after your theme initialization.
Recommended order:
Termux
   ↓
Zsh
   ↓
Oh My Zsh
   ↓
Powerlevel10k
   ↓
Termux Lock
   ↓
Fingerprint / Password
   ↓
Normal Termux prompt
The lock system does not require replacing your Powerlevel10k theme.
🔒 Security Notes
The lock data is stored locally:
~/.local/bin/termux_lock/.lock_data.enc
The current system uses Base64 encoding for the stored JSON data.
Important: Base64 is encoding, not cryptographic encryption. It prevents plain-text readability but should not be considered strong password encryption.
For stronger security, a future version can use a password hash such as:
PBKDF2
bcrypt
scrypt
Argon2
instead of storing the password directly.

⚠️ Important Notes
Fingerprint
Fingerprint authentication depends on:
Android hardware
+
Android fingerprint enrollment
+
Termux:API
+
termux-fingerprint
If any required component is unavailable, password authentication will be used.
Termux:API
For fingerprint authentication, install both:
The Termux:API package:
pkg install termux-api -y
The Termux:API Android application.
The Termux:API app should come from the same trusted source/version family as your Termux installation.
🐛 Troubleshooting
Lock: command not found
Check:
echo $PATH
Check whether the command exists:
ls -l ~/.local/bin/Lock
If necessary:
chmod +x ~/.local/bin/Lock
Temporarily add .local/bin to PATH:
export PATH="$HOME/.local/bin:$PATH"
For Zsh:
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
For Bash:
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
python: command not found
Install Python:
pkg install python -y
Check:
python --version
termux-fingerprint: command not found
Install the Termux API package:
pkg install termux-api -y
Then check:
which termux-fingerprint
Fingerprint says ERROR_NO_HARDWARE
Example:
{
  "errors": [
    "ERROR_NO_HARDWARE"
  ]
}
This means the device does not provide fingerprint hardware to the Termux API.
Password authentication will be used instead.
Lock configuration not found
Check:
ls -la ~/.my_bin/LOCK/
You should have:
setup-lock.py
termux-lock.py
termux-lock-config.py
Check lock data:
ls -la ~/.local/bin/termux_lock/

🔄 Update
To update the project:
cd Termux-Lock-System
git pull
Then copy the updated files:
cp setup-lock.py ~/.my_bin/LOCK/
cp termux-lock.py ~/.my_bin/LOCK/
cp termux-lock-config.py ~/.my_bin/LOCK/
cp lock_fingerprint.py ~/.my_bin/LOCK/
Make them executable:
chmod +x ~/.my_bin/LOCK/*.py
🧪 Development
Clone the repository:
git clone https://github.com/C-Firefly/Termux-Lock-System.git
cd Termux-Lock-System
Run setup manually:
python setup-lock.py
Run the lock manually:
python termux-lock.py
Run configuration:
python termux-lock-config.py
📜 License
This project is open-source.
You are free to:
Use it
Modify it
Improve it
Learn from it
Contribute to it
Please keep the original author credit when redistributing the project.
👨‍💻 Author
C-Firefly
GitHub:
https://github.com/C-firefly
⭐ Support the Project
If you find this project useful:
⭐ Star the repository on GitHub.
🐛 Report bugs.
💡 Suggest improvements.
🔧 Submit pull requests.
�

🔐 Protect your Termux. Keep your terminal private.
�
```