# 从正文还原第 6～13 章

[配套工程](README.md) · [装配脚本](../../scripts/stage.py) · [自动检查](../../scripts/check_stages.py)

从本书仓库根目录执行。把 9 换成 6 至 13 的任一章号，另选一个尚不存在的输出目录。脚本只从本书的代码围栏读取源文件和必要的衔接代码，不运行安装或网络请求，也不会覆盖已写的练习。

```sh
python3.13 scripts/stage.py 9 ../bid-09
cd ../bid-09
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
npm --prefix web ci
python -m pytest -q tests
npm --prefix web test
npm --prefix web run build
```

要操作阶段页面，在当前终端执行 `python -m uvicorn api.main:app --host 127.0.0.1 --port 8000`，另一个终端在同一阶段目录运行 `npm --prefix web run dev`。打开 [5173](http://127.0.0.1:5173/)。先停掉占用相同端口的整合版。阶段页始终通过 Vite 访问 API。

| 版本 | 从上一版增加什么 | 该在哪里停下来 |
| --- | --- | --- |
| [6](../../docs/chapters/bid/part-02/06.md) | 入口、健康接口、缺页样本与环境检查 | 暂停后端，标题和三页清单仍在 |
| [7](../../docs/chapters/bid/part-02/07.md) | 采购包切换与范围测试 | 切到空包，再清空，提示语应不同 |
| [8](../../docs/chapters/bid/part-02/08.md) | 逐项核对、显示出处和草稿 | 刷新后暂记丢失 |
| [9](../../docs/chapters/bid/part-02/09.md) | R2 的接口、内存回执与冲突测试 | 同一进程可回查，重启清空。R1、R3 仍在页面内 |
| [10](../../docs/chapters/bid/part-02/10.md) | 四份建表与种子 SQL，事务与历史查询 | 单独运行下方数据库实验，页面仍演示第 9 章 |
| [11](../../docs/chapters/bid/part-03/11.md) | `python call_demo.py` | 正常、超时、限流、失败、空响应、截断六种模拟返回 |
| [12](../../docs/chapters/bid/part-03/12.md) | `python check_notice.py` | 缺页不编时间，结构、来源、证据分别检查 |
| [13](../../docs/chapters/bid/part-03/13.md) | `python trial.py` | 内存实验最后得到 D0、D1、D2。切换到[整合版](README.md)再做持久化、浏览器与部署 |

阶段目录沿用整合版的 Python 与 npm 锁文件以便比较。每章的增量来自同一提交内的书页，另有一小段脚本拼装导入和组件插槽。装配时跳过了用来说明错误的反例。要看相邻章的变化，可在安装依赖前生成两份并使用 `git diff --no-index ../bid-08/web/src ../bid-09/web/src`。显示差异时命令返回 1 属正常。

## 第 10 章单独验证 PostgreSQL

先在阶段目录激活环境，准备一个**新建的**本机 PostgreSQL 练习库 `bid_test`，安装 `psql`。下面假设练习用户有权在该空库建表，本机使用已经配置的认证。不要复用整合版数据库。显式指定主机、端口和用户，口令按本机客户端的凭据机制提供。

```sh
export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=bid_worker PGDATABASE=bid_test
export DATABASE_URL="postgresql+psycopg://${PGUSER}@127.0.0.1:${PGPORT}/bid_test"
psql -X -c 'SELECT current_database(),current_user'
psql -X -v ON_ERROR_STOP=1 --single-transaction -f infra/01-schema.sql -f infra/02-missing.sql -f infra/03-decisions.sql
python pause.py
psql -X -v ON_ERROR_STOP=1 --single-transaction -f infra/04-complete.sql
python resume.py
```

`pause.py` 先在事务中故意中断，再提交两次。观察 `(2, True)` 和 `(2, False)`。恢复脚本在另一个进程写入第 3 版决定，重放旧请求返回第 2 版原回执。最后检查 6 月 6 日 09:10 当时已知的新截止时间和仍暂停的提醒。连接参数只给两份 SQL 实验脚本使用，阶段后端保持内存模式。

## 过渡到第 13、14 章整合版

从仓库中的 [examples/bid-study](README.md) 启动。整合版把逐章试验接到一份小型可运行实现上，有几处有意保留的区别。

| 概念 | 分步学习 | 单人整合版 |
| --- | --- | --- |
| 起点 | 第 9 章预置缺页，当前轮尚无决定 | 从 M0、D0 开始，接收 B1 后进入 M1 |
| 保存命令 | 第 9 章使用请求号、基础修订号、动作、来源、理由和时间 | 另交材料轮次和来源项目。服务端拒绝项目不符。此比较不能替代真实授权 |
| 材料和记录 | 第 10 章用 0、1、2 表示关系表轮次，单独维护解读、引用、决定和提醒 | M0、M1、M2 为命名快照。固定原文来自代码，命令与结果追加进事件表。提醒由决定计算 |
| 模型输出 | 第 12 章练完整结构，第 13 章用内存本演示重放 | 只接入 R2 的原页、引文和候选时间。网页不调用外部模型 |
| 展示 | 各章有意保留草稿、断线或空状态等小实验 | 整合版覆盖固定业务流程，未照搬全部原型与诊断界面 |

例如，对项目 `school` 的已接收 B1、尚未有人暂停的 R2，整合版在 `POST /api/projects/school/lots/1/requirements/R2/decisions` 接受下面的请求。若新建了练习，路径和来源项目都要换成自己的编号。

```json
{
  "source_project": "school",
  "material": "M1",
  "request_id": "pause-01",
  "base_revision": 1,
  "action": "pause",
  "source": "B1",
  "reason": "B1 指明新时间见第 2 页",
  "deadline": null
}
```

第一次成功返回 201，原样重放返回 200，同号改参数返回 409。按原地址追加 `/by-request/pause-01` 并用 GET 查询。新决定采用 `adopt`，填 M2、B2 和含时区的时间。先暂停再恢复时基础修订号为 2。若从未暂停，读取当前修订号再决定。
