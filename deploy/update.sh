#!/usr/bin/env bash
# Installed as /usr/local/bin/carnaval-deploy, owned by root.
set -euo pipefail
revision=${SSH_ORIGINAL_COMMAND:-${1:-}}
[[ "$revision" =~ ^[0-9a-f]{40}$ ]] || { echo 'Expected a commit SHA.' >&2; exit 1; }
exec 9>/srv/carnaval-data/deploy.lock
flock -w 600 9
cd /srv/carnavalBarranquilla
git fetch origin master
[[ "$(git rev-parse origin/master)" == "$revision" ]] || {
  echo 'This commit is no longer the current master. Deploy the latest tested commit.' >&2
  exit 1
}
[[ -z "$(git status --porcelain --untracked-files=no)" ]] || {
  echo 'Tracked server files have local changes; inspect before deploying.' >&2
  exit 1
}
sudo /usr/local/sbin/carnaval-backup
git checkout -B master "$revision"
venv/bin/python -m pip install -r boleteria/requirements.txt
cd boleteria
../venv/bin/python manage.py check
../venv/bin/python manage.py migrate --noinput
../venv/bin/python manage.py collectstatic --noinput
sudo /usr/bin/systemctl restart gunicorn-carnaval
curl --fail --silent --show-error --retry 8 --retry-delay 2 --retry-all-errors \
  --resolve srv2276396.hstgr.cloud:443:127.0.0.1 \
  --output /dev/null https://srv2276396.hstgr.cloud/
echo "Deployed $revision"
