# Сервер

| Файл | Что это |
|---|---|
| `physics-bot.service`, `physics-webapp.service` | бот и мини-приложение (в «песочнице», токен только в `.env`) |
| `physics-backup.*` | каждый день в 4:00 МСК: копия базы → проверка восстановлением → `/root/backups` и файл админу в Telegram |
| `physics-watch.*` | каждые 3 минуты: службы, сайт, ошибки, диск, память, сертификат, свежесть копии → сообщение админу |
| `nginx-physics112.conf` | HTTPS, ограничение частоты запросов |
| `nginx-privacy.conf` | → `/etc/nginx/conf.d/privacy.conf`: журнал посещений с IP не ведём (если нужно разобрать атаку — временно убрать и `systemctl reload nginx`) |
| `tmpfiles-nginx.conf` | → `/etc/tmpfiles.d/physics-nginx.conf`: журналы nginx не старше 14 дней |

**Выкладка** — `git push`, затем на сервере `bash /root/physics-bot/deploy/release.sh`.

База работает в режиме WAL: копировать её `cp stats.db` нельзя, только `python deploy/ops.py snapshot`.

**Восстановить базу из копии**

```
systemctl stop physics-bot physics-webapp
cd /root/physics-bot && mkdir -p /root/broken && mv stats.db stats.db-wal stats.db-shm /root/broken/ 2>/dev/null
gunzip -c /root/backups/daily-ГГГГММДД.db.gz > stats.db
systemctl start physics-bot physics-webapp
```

**Вернуть прежнюю версию кода**: `git -C /root/physics-bot checkout <коммит>` и перезапуск служб; потом `git checkout main`.
