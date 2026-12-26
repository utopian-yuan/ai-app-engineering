# AI 应用工程

**从需求到交付，构建完整的 AI 应用与企业系统。**

[从序章开始](docs/chapters/bid/00.md) · [九篇 39 章](docs/chapters/bid/README.md) · [启动工作台](examples/bid-study/README.md) · [阶段源码](examples/bid-study/STAGES.md) · [复验范围](docs/guide/verification.md)

学校刚发来一页更正公告。现场演示改成交视频，新的截止时间写在还没收到的第 2 页。AI 却报出了一个具体日期。你会让它替整个投标团队改日历吗？

《AI 应用工程：从需求到交付》围绕**企业投标全生命周期管理平台**展开。读者只需有基础编程经验。先交付一个人能使用的公告复核工具，再逐步解决多人协作、材料授权、文件处理、可追溯的 AI 建议、任务恢复与企业交接。

![真实教学工作台。原公告与更正同屏，固定回放猜出 19 日，校验器提示依据不足，提醒仍为 12 日。](docs/images/bid/review.png)

## 先完成一次复核

[拿四页练习材料](docs/chapters/bid/samples.md)，或用 Python 3.13、Node.js 24 和 npm 在本机运行下列命令。建议先克隆仓库并进入根目录。默认使用 SQLite、虚构材料和固定回放，无需模型密钥。

```sh
cd examples/bid-study
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m alembic upgrade head
npm --prefix web ci
npm --prefix web run build
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

打开 [本机工作台](http://127.0.0.1:8000/)，点“新建练习”，接收 B1 并分析截止时间。核实改期后亲手暂停提醒，补入 B2，停下来观察。为什么此时还不应该恢复？[核对这四步](docs/guide/acceptance.md)。Windows 激活方式、测试和常见问题见[运行手册](examples/bid-study/README.md)。

## 两条线，交付同一个应用

| 你要完成的事 | 适合从哪里开始 | 交给下一位读者什么 |
| --- | --- | --- |
| 把客户的想法变成可检验的需求 | [1～5 章](docs/chapters/bid/part-01/01.md) | 业务模型、原型、技术取舍与七张验收卡 |
| 让 AI 参与研发 | [6～10 章](docs/chapters/bid/part-02/06.md) | 逐步装配的 React 页面、FastAPI 接口、PostgreSQL 事务练习 |
| 把 AI 建进应用 | [11～14 章](docs/chapters/bid/part-03/11.md) | 校验过的模型建议、单人工作台、容器试装与备份 |
| 把工具交给团队 | [15～25 章](docs/chapters/bid/part-04/15.md) | 账号和权限设计、检索实验、业务流程、Word 与 Excel 回读 |
| 让 Agent 承担可核查的任务 | [26～33 章](docs/chapters/bid/part-06/26.md) | PDF 审查、审批与恢复、协作研发、质量与风险评测 |
| 交接并独立应对下一次改动 | [34～39 章](docs/chapters/bid/part-08/34.md) | 对账、上线与回退演练、验收单、两道独立开发题 |

前端使用 React、TypeScript、Vite、Tailwind CSS，按 shadcn/ui 的源码组件方式维护按钮。后端采用 Python、FastAPI 模块化单体，演示 SQLite 与 PostgreSQL 两条存储路径。

**当前提供**序章和九篇 39 章书稿，配套[单人工作台](examples/bid-study/)、[独立实验](examples/bid-study/LABS.md)和[交付演练](examples/bid-study/DELIVERY.md)。多人平台涉及的登录、组织治理、完整业务流程与生产运维包含设计推演和读者实作任务。在线模型调用单独启用。请只在隔离练习环境中使用合成材料。

[分专题阅读](docs/README.md) · [贡献与勘误](CONTRIBUTING.md) · [商业化选学](docs/extensions.md) · [早期会议助手及 ch01、ch02 标签](docs/legacy.md)
