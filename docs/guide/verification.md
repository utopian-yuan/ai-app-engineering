# 整合版复验记录

[全书目录](../chapters/bid/README.md) · [单人工作台](../../examples/bid-study/README.md) · [七张验收卡](acceptance.md) · [接手人记录单](handover.md)

本次复验使用仓库内的虚构学校公告与合成对照数据。复验日期为 2026 年 12 月 26 日。取用代码时以同一提交的书稿和锁文件为准。各篇的 REVIEW.md 是初稿期间的检查记录，可能使用当时的短编号或描述当时还没有的实现。

## 做过的检查

| 对象 | 实际检查 | 复现办法 |
| --- | --- | --- |
| 正文 | 序章 7 节、39 章 306 节，章名和节名按九篇大纲核对。检查 39 个章入口、相邻章节、本地相对链接、原文和第 14 章四份配置 | 根目录 `python3.13 -B scripts/check_book.py` |
| 图 | Chromium 本地渲染 17 张 Mermaid 图。四步对照图有浅色、深色和附交班题版本。工作台截图取自固定回放 | [图源与读图题](acceptance.md)、[浏览器脚本](../../examples/bid-study/tests/browser.py) |
| 逐章代码 | 取出第 6～13 章，构建 6、7、8、9、13 章页面并运行对应前后端测试，运行 11～13 章固定实验及后文 13 章的指定独立片段 | [装配与检查](../../scripts/check_stages.py) |
| 关系表 | PostgreSQL 16 空库执行 01～03、暂停、04、恢复。首次写入成功、同号重放未再写入，09:10 查到 B1 暂停 | [第 10 章步骤](../../examples/bid-study/STAGES.md) |
| 整合版与独立规则 | Python 3.13 下 21 项测试通过。工作台 10 项测试分别用 SQLite 和 PostgreSQL 16 运行，其余 11 项用独立夹具。Node.js 24 下前端 3 项测试、类型检查和构建通过 | [测试源码](../../examples/bid-study/tests/)与[前端用例](../../examples/bid-study/web/src/model.test.ts) |
| 单机部署 | 容器内 PostgreSQL 17、独立迁移、FastAPI、Nginx。API 就绪，代理配置通过。桌面和 390 像素视口演练，连续两个新项目各留下五条人工决定 | [容器试装](../../examples/bid-study/DELIVERY.md) |
| 中断与恢复 | 实际切断保存后的响应，原号回查 200。重启数据库和 API，再从同一实例的空库还原备份，有序比对项目、事件与迁移版。独立抽查 R2，A1 为 12 日，B1 暂停，B2 为 18 日 | [断线检查细节](pairing.md)、[还原脚本](../../examples/bid-study/infra/check_restore.sh) |
| 文件与工具 | 生成并回读 DOCX、XLSX 和五页 PDF，改公式、缺签署、未读页会得到不同处理。审批后模拟断线，重开 SQLite 仍只有一张任务单 | [独立实验](../../examples/bid-study/LABS.md) |

## 如何解释这份结果

1. 工作台只接固定公告，保留人作出的决定。网页用固定回放。在线适配器只用 HTTP 替身验收，未向外部模型发送测试或产生模型调用费。手工向量、固定提案和角色夹具没有测试模型的实际能力。
2. 登录、企业组织、自由上传、大规模检索、真实队列、多 Agent 运行、跨环境持续交付等内容有设计、局部实验和读者实作，尚未整合成可直接上线的企业平台。相邻工程的结果不会计入本书复验。
3. 实验使用单机和隔离数据库。同机恢复没有覆盖异地故障、独立主机换机、Windows 实测、真实证书和客户验收。Office 回读基于 Python 库，实际分页和签章需各自验证。毕业题需要自行完成产品。
4. Python 测试期间 Starlette 的测试客户端触发一条 AnyIO 弃用提示。保留依赖锁供复现，后续升级时复查。旧会议助手测试独立保留。

持续集成运行结果见 [GitHub Actions](https://github.com/utopian-yuan/ai-app-engineering/actions)。托管检查覆盖的范围以[具体工作流](../../.github/workflows/check.yml)为准。
