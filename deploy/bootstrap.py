"""One-time installation on the empty Ubuntu VPS; run as root over SSH.

Never imports demo data, resets a password, or replaces an existing database.
The repository and virtual environment must already be installed.
"""
import json
import os
from pathlib import Path
import pwd
import grp
import secrets
import subprocess


def run(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, **kwargs)


def write(path, content, mode=0o644):
    target = Path(path)
    target.write_text(content, encoding="utf-8")
    target.chmod(mode)


repo = Path("/srv/carnavalBarranquilla")
data = Path("/srv/carnaval-data")
app = repo / "boleteria"
python = str(repo / "venv/bin/python")
hostname = "srv2276396.hstgr.cloud"
uid = pwd.getpwnam("deploy").pw_uid
gid = grp.getgrnam("www-data").gr_gid
repo.chmod(0o755)
data.mkdir(exist_ok=True)
os.chown(data, uid, gid)
data.chmod(0o750)
(data / "media").mkdir(exist_ok=True)
os.chown(data / "media", uid, gid)
(data / "media").chmod(0o2755)

env_path = data / ".env"
if not env_path.exists():
    # Refuse to repurpose any existing database or role.
    existing = run("runuser", "-u", "postgres", "--", "psql", "-Atc",
                   "SELECT datname FROM pg_database WHERE datname='boletas_db' "
                   "UNION ALL SELECT rolname FROM pg_roles WHERE rolname='carnaval';",
                   capture_output=True).stdout.strip()
    if existing:
        raise SystemExit("Database or role already exists; inspect before provisioning.")
    db_password = secrets.token_urlsafe(48)
    run("runuser", "-u", "postgres", "--", "psql", "-v", "ON_ERROR_STOP=1",
        input=f"CREATE ROLE carnaval LOGIN PASSWORD '{db_password}';\nCREATE DATABASE boletas_db OWNER carnaval;\n")
    env = {
        "DJANGO_SECRET_KEY": secrets.token_urlsafe(64),
        "HMAC_SECRET_KEY": secrets.token_urlsafe(64),
        "DJANGO_DEBUG": "0",
        "DJANGO_ALLOWED_HOSTS": f"{hostname},localhost,127.0.0.1",
        "DJANGO_CSRF_TRUSTED_ORIGINS": f"https://{hostname}",
        "DJANGO_TRUST_PROXY": "1",
        "DJANGO_SECURE_SSL_REDIRECT": "1",
        "DJANGO_SESSION_COOKIE_SECURE": "1",
        "DJANGO_CSRF_COOKIE_SECURE": "1",
        "DJANGO_SECURE_HSTS_SECONDS": "3600",
        "DB_NAME": "boletas_db", "DB_USER": "carnaval", "DB_PASSWORD": db_password,
        "DB_HOST": "127.0.0.1", "DB_PORT": "5432",
        "PAYMENTS_ENABLED": "0", "ENABLE_GOOGLE_AUTH": "0",
        "STRIPE_SECRET_KEY": "", "STRIPE_PUBLISHABLE_KEY": "", "STRIPE_WEBHOOK_SECRET": "",
        "EMAIL_BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "EMAIL_HOST": "smtp.hostinger.com", "EMAIL_PORT": "465",
        "EMAIL_USE_SSL": "1", "EMAIL_USE_TLS": "0",
        "EMAIL_HOST_USER": "", "EMAIL_HOST_PASSWORD": "",
    }
    write(env_path, "".join(f"{k}={v}\n" for k, v in env.items()), 0o600)
    os.chown(env_path, uid, pwd.getpwnam("deploy").pw_gid)

for link, target in [(app / ".env", env_path), (app / "media", data / "media")]:
    if link.is_symlink():
        if link.resolve() != target.resolve():
            raise SystemExit(f"Unexpected symlink: {link}")
    elif link.exists():
        raise SystemExit(f"Refusing to replace existing path: {link}")
    else:
        link.symlink_to(target)

run("runuser", "-u", "deploy", "--", python, "manage.py", "check", cwd=app)
run("runuser", "-u", "deploy", "--", python, "manage.py", "migrate", "--noinput", cwd=app)
run("runuser", "-u", "deploy", "--", python, "manage.py", "collectstatic", "--noinput", cwd=app)

# Create exactly one initial user; never modify an existing account.
admin_file = Path("/root/carnaval-admin-initial.json")
if not admin_file.exists():
    admin = {"username": "admin", "email": "carnaval.barranquilla.atl@gmail.com",
             "password": secrets.token_urlsafe(24)}
    write(admin_file, json.dumps(admin), 0o600)
else:
    admin = json.loads(admin_file.read_text())
admin_script = """
import json, os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boletas_qr.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
data = json.loads(input())
User = get_user_model()
if not User.objects.exists():
    User.objects.create_superuser(**data)
    print('Initial administrator created.')
else:
    print('Existing users preserved; administrator creation skipped.')
"""
# Pass credentials on stdin, never in command-line arguments or logs.
run("runuser", "-u", "deploy", "--", python, "-c", admin_script,
    input=json.dumps(admin) + "\n", cwd=app)

write("/etc/systemd/system/gunicorn-carnaval.service", """[Unit]
Description=Carnaval Django application
After=network.target postgresql.service

[Service]
User=deploy
Group=www-data
WorkingDirectory=/srv/carnavalBarranquilla/boleteria
Environment=PYTHONDONTWRITEBYTECODE=1
ExecStart=/srv/carnavalBarranquilla/venv/bin/gunicorn boletas_qr.wsgi:application --bind 127.0.0.1:8001 --workers 2 --threads 2 --timeout 60 --access-logfile - --error-logfile -
Restart=on-failure
RestartSec=3
UMask=0027
PrivateTmp=true
NoNewPrivileges=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/srv/carnaval-data

[Install]
WantedBy=multi-user.target
""")
write("/etc/nginx/sites-available/carnaval", """server {
    listen 80;
    listen [::]:80;
    server_name HOSTNAME;
    client_max_body_size 25m;
    location /static/ {
        alias /srv/carnavalBarranquilla/boleteria/staticfiles/;
        expires 7d;
    }
    location /media/ {
        alias /srv/carnaval-data/media/;
        add_header X-Content-Type-Options nosniff;
    }
    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
""".replace("HOSTNAME", hostname))
enabled = Path("/etc/nginx/sites-enabled/carnaval")
if not enabled.exists():
    enabled.symlink_to("/etc/nginx/sites-available/carnaval")
run("nginx", "-t")
run("systemctl", "daemon-reload")
run("systemctl", "enable", "--now", "gunicorn-carnaval")
run("systemctl", "reload", "nginx")
print("Application provisioned. Configure HTTPS before signing in.")
