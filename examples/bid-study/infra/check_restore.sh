#!/usr/bin/env bash
# 已有一套专用教学实例。还原到新库，原库只读，不删除任何库。
set -euo pipefail
: "${COMPOSE_PROJECT_NAME:?请先设置练习项目名}"
case "$COMPOSE_PROJECT_NAME" in bid-study-*) ;; *) echo "请指定独立的 bid-study- 练习项目"; exit 1 ;; esac
umask 077
mkdir -p .local
trial_dir="$(mktemp -d .local/restore-XXXXXXXX)"
restored="restore_$(date +%Y%m%d%H%M%S)_$$"
db_exec() { docker compose exec -T db "$@"; }
dump_rows() {
  db_exec psql -U postgres -X -q -A -t -v ON_ERROR_STOP=1 -d "$1" \
    -c "SELECT row_to_json(t) FROM (SELECT project FROM spaces ORDER BY project) AS t;
        SELECT row_to_json(t) FROM (SELECT id,project,key,command,result FROM ledger ORDER BY id) AS t;
        SELECT version_num FROM alembic_version ORDER BY version_num;"
}
echo "恢复库 ${restored}，检查目录 ${trial_dir}"
dump_rows bid_trial > "$trial_dir/before"
db_exec pg_dump -U postgres -Fc -d bid_trial > "$trial_dir/school.dump"
db_exec createdb -U postgres "$restored"
db_exec pg_restore -U postgres -e -d "$restored" < "$trial_dir/school.dump"
dump_rows "$restored" > "$trial_dir/after"
cmp "$trial_dir/before" "$trial_dir/after"
db_exec psql -U postgres -X -A -t -v ON_ERROR_STOP=1 -d "$restored" \
  -c "SELECT project, count(*) FROM ledger WHERE result->>'kind'='decision' GROUP BY project ORDER BY project;"
echo "项目、事件明细与迁移版本一致。请另行复核决定和出处。"
