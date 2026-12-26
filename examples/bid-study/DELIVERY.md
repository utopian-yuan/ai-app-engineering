# 第 14 章单人试装与第 35～37 章交接练习

[工作台](README.md) · [镜像和进程说明](../../docs/chapters/bid/part-03/14.md) · [交接单](../../docs/guide/handover.md)

适用于有 Docker、Compose 插件、Python 3.13 和 Bash 的独立练习环境。从 `examples/bid-study` 操作。只处理虚构公告。Web 入口只绑定主机回环地址，数据库不映射宿主机端口。准备新的项目名、密钥目录和空闲端口。确认 Docker 当前目标属于自己且没有同名卷。全程在同一个终端进行。第 14 章的手动角色创建与下面的辅助命令任选一种，项目名和端口统一采用自己这一组值。

## 从空库安装

```sh
docker context show
docker compose version
export COMPOSE_PROJECT_NAME=bid-study-first
export TRIAL_RELEASE=r1
export TRIAL_PORT=18080
export TRIAL_SECRETS_DIR="$PWD/.local/trial-first"
python3.13 infra/setup_trial.py prepare
docker compose config -q
docker build -f infra/api.Dockerfile -t "bid-study-api:$TRIAL_RELEASE" .
docker build -f infra/web.Dockerfile -t "bid-study-web:$TRIAL_RELEASE" .
docker compose pull db
docker compose up -d --pull never --wait db
python3.13 infra/setup_trial.py init-role
docker compose up -d --pull never --wait web
docker compose ps -a
docker compose exec -T web nginx -t
curl -fsS "http://127.0.0.1:${TRIAL_PORT}/api/ready"
```

[准备脚本](infra/setup_trial.py)使用两个独立随机值，存到 0700 的新目录。各容器只挂载对应单个文件，允许容器内不同运行用户读取。父目录须保持私有。脚本不会覆盖已有目录或角色。角色通过 psql 的口令输入创建，迁移与运行共用普通账号，仅适合本次教学。保留凭据与配置以便重启。真实部署应使用相应环境的密钥管理和独立权限。

API 与数据库应为 healthy，迁移进程完成并退出 0。若地址池不足，先核对本人的练习网络。不要批量清理其他项目。数据库已初始化后恢复试装时，继续运行 `docker compose up -d --pull never --wait web` 即可。

## 重启后回查

按[七张验收卡](../../docs/guide/acceptance.md)走一轮，或按[浏览器测试说明](README.md)安装 Playwright 后运行 `python tests/browser.py "http://127.0.0.1:${TRIAL_PORT}"`。记下返回的练习地址和 D1 请求号。

```sh
docker compose restart db
docker compose up -d --pull never --wait db
docker compose restart api
docker compose ps -a
```

等待 API 恢复健康，再查原地址。重启中入口可能暂时返回 502。复查同一条暂停理由与 B1 原文。最新一笔 R2 应当仍按 B2 提醒，补页不能抹掉 D1。

## 只读源库，还原到新库

先暂停新的操作，等全部请求完成。再执行下列命令。

```sh
bash infra/check_restore.sh
```

[脚本](infra/check_restore.sh)先取有序项目与事件、迁移版本，再用 PostgreSQL 自定义格式备份，创建同一隔离实例上的新库并还原，使用 `cmp` 比较前后记录。输出中保留恢复库名、目录和每个项目的决定数。完整走一轮应当有五笔。另选一条项目号，用 psql 在恢复库中核对历史。把下方两个值替换为自己的实验记录。

```sh
export RESTORE_DB=restore_替换为实际编号
export SCHOOL_PROJECT=school-替换为实际编号
docker compose exec -T db psql -U postgres -d "$RESTORE_DB" -X -v pid="$SCHOOL_PROJECT" <<'SQL'
SELECT result->>'revision', result->>'source', result->>'deadline'
FROM ledger
WHERE project = :'pid' AND result->>'item' = 'R2'
ORDER BY id;
SQL
```

预期三行依次对应 A1 原日期、B1 空值、B2 新日期。脚本不删原库、恢复库或练习备份。若同一实例已不存在，不能用这次演练代替异机恢复。第 14 章另列独立环境、角色、构建物和备份核对步骤。本例原页固化在代码内，还原时要保留相同版本的应用源码。

## 交班与停止

先填[交接单](../../docs/guide/handover.md)。记下源码提交、镜像标识、项目名、迁移版本、端口、试用限制和备份位置，只交接密钥领取方式。用 `docker compose stop` 停止本次练习，之后在相同配置下用 `docker compose up -d --pull never --wait web` 启动。删卷会连同数据一起删除。本例没有向公网发布服务、进行异地灾备或验证多人权限。
