# 同一条业务规则，两套工程怎样读

[教学工作台](../examples/bid-study/README.md) · [固定产品快照](https://github.com/utopian-yuan/ontology-bid/tree/97d8deb8865fab24ed0e5a7554e960bd0923b236) · [核对方法](verification/README.md)

## 先沿着一次保存走

1. 在 [App.tsx](../examples/bid-study/web/src/App.tsx) 找到 send。先记住待核命令。写入请求失去响应时，刷新不会替人决定要再发一份新请求。
2. 到 [main.py](../examples/bid-study/api/main.py) 看来源和路径，再在 [store.py](../examples/bid-study/api/store.py) 找 transact。相同请求号先查已有记录，改变内容则拒绝。
3. 在 [domain.py](../examples/bid-study/api/domain.py) 比较 attach、decide 和 state。补页改变可读材料。提醒由最近的人工决定投影而来。
4. 对照[回归用例](../examples/bid-study/tests/test_review.py)，亲手找出“初始决定”“暂停”“恢复”的差别。

## 再看产品中的相邻问题

| 工程决定 | 教学工作台 | 产品 dev5 的对照位置 |
| --- | --- | --- |
| 如何展示 | React、TypeScript、Vite 练习组件与异步状态 | FastAPI、Jinja2 和静态资源，读 bid/templates 下审标与知识页面 |
| 如何保存 | SQLAlchemy、Alembic，SQLite 或 PostgreSQL | 读 bid/schema.sql 与业务记录，确认对象和稿次 |
| 如何核验 | 四页合成原文、固定候选和独立 Python 规则 | 读 bid/ontology 下的查询、约束和 bid/review.py 的逐页校验 |
| 如何执行 | 单人回执和 SQLite 独立补证实验 | 读 bid/assistant、bid/corrections.py 与补证回归，查当前角色及批准 |
| 如何交接 | 试装、备份、单项核验与独立委托 | 按产品手册区分可复盘的内部记录和对外文件包 |

这些模块之间没有自动的数据同步。教学工程的项目参数校验只处理明示冲突，无法证明企业身份或原件归属。读产品时先找可信身份和文件来源，再找每一次重新授权的位置。
