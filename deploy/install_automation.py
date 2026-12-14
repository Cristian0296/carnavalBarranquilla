"""Install backup timer and restricted GitHub deployment access. Run as root."""
from pathlib import Path
import os
import pwd
import subprocess


def run(*args):
    subprocess.run(args, check=True)


repo = Path("/srv/carnavalBarranquilla")
for source, destination in [
    ("deploy/backup.sh", "/usr/local/sbin/carnaval-backup"),
    ("deploy/update.sh", "/usr/local/bin/carnaval-deploy"),
]:
    run("bash", "-n", str(repo / source))
    run("install", "-m", "755", "-o", "root", "-g", "root", str(repo / source), destination)

sudoers = Path("/etc/sudoers.d/carnaval-deploy")
sudoers.write_text("deploy ALL=(root) NOPASSWD: /usr/local/sbin/carnaval-backup \"\", /usr/bin/systemctl restart gunicorn-carnaval\n")
sudoers.chmod(0o440)
run("visudo", "-cf", str(sudoers))

key = Path("/root/carnaval-actions-ed25519")
if not key.exists():
    run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key), "-C", "github-actions-carnaval")
public_key = Path(str(key) + ".pub").read_text().strip()
account = pwd.getpwnam("deploy")
ssh = Path(account.pw_dir) / ".ssh"
ssh.mkdir(mode=0o700, exist_ok=True)
os.chown(ssh, account.pw_uid, account.pw_gid)
authorized = ssh / "authorized_keys"
existing = authorized.read_text() if authorized.exists() else ""
entry = 'restrict,command="/usr/local/bin/carnaval-deploy" ' + public_key
if public_key not in existing:
    authorized.write_text(existing.rstrip() + "\n" + entry + "\n")
authorized.chmod(0o600)
os.chown(authorized, account.pw_uid, account.pw_gid)

Path("/etc/systemd/system/carnaval-backup.service").write_text("""[Unit]
Description=Backup Carnaval database, uploads and configuration
After=postgresql.service

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/carnaval-backup
""")
Path("/etc/systemd/system/carnaval-backup.timer").write_text("""[Unit]
Description=Daily Carnaval backup

[Timer]
OnCalendar=*-*-* 08:00:00 UTC
RandomizedDelaySec=10m
Persistent=true

[Install]
WantedBy=timers.target
""")
run("systemctl", "daemon-reload")
run("systemctl", "enable", "--now", "carnaval-backup.timer")
run("/usr/local/sbin/carnaval-backup")
print("Backup timer and restricted deployment key installed.")
