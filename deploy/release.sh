#!/bin/bash
# Выкладка на сервере: снимок базы → git pull → перезапуск → проверка, что всё поднялось.
set -e
cd /root/physics-bot
venv/bin/python deploy/ops.py snapshot
git pull -q origin main
systemctl restart physics-webapp.service physics-bot.service
for i in $(seq 30); do
  sleep 1
  curl -sf -o /dev/null http://127.0.0.1:8080/ && break
done
sleep 4
git log --oneline -1
systemctl is-active physics-bot.service physics-webapp.service
curl -s -o /dev/null -w "сайт: %{http_code}\n" https://physics112.space/
journalctl -u physics-bot.service -u physics-webapp.service --since "-1 min" -o cat | grep -E "^(ERROR|CRITICAL)|Traceback" | head -5 || true
