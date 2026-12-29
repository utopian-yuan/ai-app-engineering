<div align="center">

<img src="images/logo.svg" width="72" alt="AI 工程技术系列">

# AI 应用工程

**从需求到交付，构建完整的 AI 应用与企业系统。**

**简体中文** · [English](README.en.md)　｜　[在线阅读](https://utopian-yuan.github.io/ai-app-engineering/)　·　[下载与版本](#下载与版本)　·　[配套实验室](examples/lab/README.md)　·　[三书对读](project/cross-book.md)

</div>

| **01 ｜ 从需求到交付** | **02 ｜ 投标复核工作台** |
| :---: | :---: |
| [<img src="images/cover.png" alt="AI 应用工程，从需求到交付" width="172">](book/目录.md) | [<img src="docs/images/bid/review.png" width="450" alt="教学工作台中，AI 提出的 19 日找不到原文依据，旧提醒仍按 12 日显示">](examples/bid-study/README.md) |
| 袁梦伟 著 · 序章与九篇 39 章 | 单人教学版 · 本机运行 · 固定回放免密钥 |
| [**从序章开始**](book/00.md) · [完整目录](book/目录.md) · [PDF](books/ai-app-engineering.pdf) | [**启动工作台**](examples/bid-study/README.md) · [逐章源码](examples/bid-study/STAGES.md) · [查看实战项目](project/README.md) |

## 为什么写这本书

一页更正公告写着“现场演示改为提交视频”，新截止时间却在还没收到的第 2 页。AI 报出了 19 日。你能先让同事退掉车票吗？如果复核人按下“暂停旧提醒”就断了网，接手的人怎么知道操作是否成功？

写这本书，是想把一个开发者从接到这样的委托，到能把系统交给另一个人使用、维护和升级的过程讲清楚。你会写出第一个页面，跟着一笔决定走过接口和数据库，处理模型猜错、权限变化、任务中断，再练习部署、恢复和验收。

## 三本书，一个实战项目

| 想解决的问题 | 从这里读 | 拿什么去对照 |
| --- | --- | --- |
| AI 如何找到原文、判断信息够不够、调用工具？ | [《从 AI 基础到 Agent 工程》](https://github.com/utopian-yuan/llm-agent-book) | 第 32 章更正公告、第 44 章投标复核 |
| 企业里“拥有合同”“本稿附了合同”和“允许使用”有什么区别？ | [《本体工程》](https://github.com/utopian-yuan/ontology-book) | 身份、证据、规则与受控行动 |
| 怎样把这些判断做进系统并交付？ | [《AI 应用工程》](book/目录.md) | 需求、代码、实验、发布和两次独立委托 |

**共同实战项目**　[企业投标全生命周期管理平台 ontology-bid](https://github.com/utopian-yuan/ontology-bid) 涵盖商机、立项、知识、编标、报价、审标和交接。试试[合同错附与补证](project/cases/contract-review.md)，再查[每一章对应的产品源码与验证入口](project/chapter-map.md)。本书可独立学习，产品另仓维护。

## 从哪里开始

- **会基础编程，第一次做完整系统**　先读[序章](book/00.md)，用[四页纸](docs/chapters/bid/samples.md)做一次人工复核，跟到[个人工具](book/part-03/13.md)和[容器试装](book/part-03/14.md)。
- **只熟悉前端或后端**　从[第 7 章](book/part-02/07.md)改一次采购包切换，沿着[第 9 章](book/part-02/09.md)的保存按钮追到[数据库](book/part-02/10.md)。
- **能做全栈应用**　从[第 20 章](book/part-04/20.md)找出检索漏项，在[第 26、27 章](book/part-06/26.md)核对错页、批准与回执。
- **负责架构与交付**　先看[第 4 章](book/part-01/04.md)的取舍，再拿[交付单](docs/guide/handover.md)独立走一遍恢复和升级。

## 动手做一次

下载源码或解压学习包，在根目录运行。只查看题目和项目对照无需安装依赖。

```sh
python3 lab.py guide 7
python3 lab.py start 7 ../我的第七章
python3 lab.py project 26
```

先自己改一次，再取[参考工程并执行验收](examples/lab/README.md)。初学者可以先读[补课指南](guides/README.md)，学完回原步骤重试。

**把 AI 接进应用**　从[候选校验](book/part-03/12.md)走到有权限和回执的[业务 Agent](book/part-06/27.md)。

**用 AI 开发应用**　从[小范围委托](book/part-02/07.md)走到[多 Agent 协同研发](book/part-07/30.md)，自己审差异、做反例和决定是否合入。

教学栈采用 React、TypeScript、Vite、Tailwind CSS、shadcn/ui 风格的源码组件和 Python、FastAPI 模块化单体。整合版可用 SQLite 或 PostgreSQL。多人平台部分有独立实验、设计任务与交付演练。[哪些已经验证](docs/guide/verification.md) · [技术选型对照](project/architecture.md)

## 下载与版本

| 版本 | 阅读 | 实验与源码 |
| --- | --- | --- |
| **第一版 AAE-01** · 39 章，含序章共 313 节 | [在线阅读](https://utopian-yuan.github.io/ai-app-engineering/) · [下载 PDF](https://utopian-yuan.github.io/ai-app-engineering/books/ai-app-engineering.pdf) | [下载离线学习包](https://utopian-yuan.github.io/ai-app-engineering/books/AAE-01.zip) · [版本核对](books/README.md) |
| 第二版 · 修订设计 | [拟定 47 章与 25 个教学节点](docs/planning/README.md) | [制作规范与联校样例](docs/planning/edition-2/production/README.md) |
| 会议助手旧课 | [历史入口及 ch01、ch02](docs/legacy.md) | [旧课示例](examples/meeting-actions/) |

## 全书目录

[前言](book/00-前言.md) · [如何使用本书](book/00-如何使用本书.md) · [按小节查](book/目录.md) · [按实验查](examples/实验路线.md) · [按问题查](docs/README.md)

<!-- contents -->

<details>
<summary>序章</summary>

- [序章　一个人能完成一个企业级 AI 系统吗](book/00.md)

</details>

<details>
<summary>第一篇　从一个业务想法到一份完整的产品方案</summary>

- [第 1 章　客户说，他想做一个 AI 投标系统](book/part-01/01.md)
- [第 2 章　怎样做好需求分析与业务建模](book/part-01/02.md)
- [第 3 章　怎样设计一个真正有用的产品](book/part-01/03.md)
- [第 4 章　怎样完成系统架构与技术选型](book/part-01/04.md)
- [第 5 章　怎样制定一份可执行的研发计划](book/part-01/05.md)

</details>

<details>
<summary>第二篇　人与 AI 怎样共同开发一个应用</summary>

- [第 6 章　搭建 AI 原生研发工作环境](book/part-02/06.md)
- [第 7 章　怎样让 AI 理解并参与一个软件项目](book/part-02/07.md)
- [第 8 章　开发第一张真正可用的业务页面](book/part-02/08.md)
- [第 9 章　让前端和后端协作起来](book/part-02/09.md)
- [第 10 章　怎样设计和使用数据库](book/part-02/10.md)

</details>

<details>
<summary>第三篇　从大模型调用到第一个完整的 AI 应用</summary>

- [第 11 章　理解大模型并接入模型服务](book/part-03/11.md)
- [第 12 章　提示词工程、上下文工程与结构化输出](book/part-03/12.md)
- [第 13 章　开发第一个可以交付的 AI 公告复核工具](book/part-03/13.md)
- [第 14 章　把第一个 AI 应用部署到服务器](book/part-03/14.md)

</details>

<details>
<summary>第四篇　从个人工具到企业级应用</summary>

- [第 15 章　登录、账号与用户身份](book/part-04/15.md)
- [第 16 章　企业组织、项目空间与数据权限](book/part-04/16.md)
- [第 17 章　怎样管理和解析企业的海量文件](book/part-04/17.md)
- [第 18 章　怎样让后台任务可靠地运行](book/part-04/18.md)
- [第 19 章　建设企业知识中心](book/part-04/19.md)
- [第 20 章　开发一个真正可靠的 RAG 系统](book/part-04/20.md)

</details>

<details>
<summary>第五篇　怎样开发一个复杂的业务系统</summary>

- [第 21 章　从发现商机到决定是否投标](book/part-05/21.md)
- [第 22 章　业务流程、状态机与团队任务协作](book/part-05/22.md)
- [第 23 章　怎样让 AI 编写一份完整的标书](book/part-05/23.md)
- [第 24 章　让系统与 Word、Excel 真正协作](book/part-05/24.md)
- [第 25 章　报价、成本与企业经营数据](book/part-05/25.md)

</details>

<details>
<summary>第六篇　让 AI 真正参与企业业务</summary>

- [第 26 章　开发一个可以独立使用的智能审标系统](book/part-06/26.md)
- [第 27 章　从工具调用到能够执行任务的 Agent](book/part-06/27.md)
- [第 28 章　复杂 Agent 的编排、协作与恢复](book/part-06/28.md)
- [第 29 章　从问题整改到投标最终交付](book/part-06/29.md)

</details>

<details>
<summary>第七篇　怎样高质量地研发一个 AI 应用</summary>

- [第 30 章　从 AI 编程到多 Agent 协作研发](book/part-07/30.md)
- [第 31 章　怎样测试一个复杂的 AI 应用](book/part-07/31.md)
- [第 32 章　怎样判断 AI 的效果到底好不好](book/part-07/32.md)
- [第 33 章　怎样保障应用、数据与 AI 的安全](book/part-07/33.md)

</details>

<details>
<summary>第八篇　从开发完成到企业交付</summary>

- [第 34 章　管理后台、系统配置与运营能力](book/part-08/34.md)
- [第 35 章　建立可以持续发布的生产环境](book/part-08/35.md)
- [第 36 章　系统上线之后发生了什么](book/part-08/36.md)
- [第 37 章　怎样完成一次企业软件交付](book/part-08/37.md)

</details>

<details>
<summary>第九篇　独立开发者的毕业实战</summary>

- [第 38 章　这一次，请你独立开发一个新功能](book/part-09/38.md)
- [第 39 章　客户又提出了一个新需求](book/part-09/39.md)

</details>

<!-- /contents -->

[共用材料](docs/chapters/bid/samples.md) · [术语与编号](docs/guide/cases.md) · [七项验收](docs/guide/acceptance.md) · [商业化选学](docs/extensions.md) · [后记](book/99-后记.md)

## 仓库导航

| 入口 | 适用任务 |
| --- | --- |
| [book/](book/目录.md) · [books/](books/README.md) | 读书、下载与还原同版内容 |
| [examples/](examples/lab/README.md) · [guides/](guides/README.md) | 取练习、装配源码、补基础与排错 |
| [project/](project/README.md) · [references/](references/README.md) | 对读三本书、核对产品版本与原始资料 |
| [docs/](docs/README.md) · [scripts/](scripts/) | 阅读路线、编务、验证和出版工具 |

## 作者与交流

袁梦伟 · [广州启明致远智能技术有限公司 VENAEON](https://www.venaeon.com/#overview) · [企业 AI 应用与项目合作](https://www.venaeon.com/#contact)

欢迎在 [GitHub Issues](https://github.com/utopian-yuan/ai-app-engineering/issues) 讨论开发取舍、提交勘误或分享复现结果。附上版次、章号、可公开的输入、预期与实见。请勿上传客户资料、密钥或含账号的日志。

[贡献指南](CONTRIBUTING.md) · [写作规范](WRITING.md) · [版本变化](CHANGELOG.md)

## 资料与许可

本项目自有书稿与源码采用 [MIT 许可](LICENSE)。复制或分发这些内容或其实质部分时，请保留版权声明和许可声明。作者、出处与适用范围见 [NOTICE](NOTICE)。

[引用资料](references/README.md)、第三方软件和关联项目各自遵循原有许可。
