# Hermes Memory Cloud Backup

自动备份自 `company-pc` (`C:\Users\Administrator\AppData\Local\hermes`)。

## 包含内容
- `SOUL.md`：人格与行为设定
- `memories/MEMORY.md`、`memories/USER.md`：长期记忆与用户画像
- `skills/`：自定义与已安装技能
- `cron/jobs.json`：定时主动心跳配置
- `config.yaml`：基础配置（敏感密钥已自动脱敏）
- `db/*.db.gz`：`state.db`、`kanban.db`、`projects.db` 的 SQLite 一致性热备快照

## 新电脑恢复方法
1. 在新电脑安装 Hermes 并先停止 Gateway。
2. 将 `SOUL.md`、`memories/`、`skills/`、`cron/jobs.json` 复制到新电脑的 Hermes 数据目录。
3. 解压 `db/*.db.gz` 为 `.db` 文件覆盖到 Hermes 数据根目录（注意删除旧的 `-wal`/`-shm`）。
4. 重新配置 `.env` 模型密钥与微信/聊天渠道后启动即可。
