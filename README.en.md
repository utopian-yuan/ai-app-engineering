<div align="center">

<img src="images/logo.svg" width="72" alt="AI Engineering series">

# AI Application Engineering

**From requirements to delivery**

[简体中文](README.md) · **English**　｜　[Read online](https://utopian-yuan.github.io/ai-app-engineering/) · [PDF](books/ai-app-engineering.pdf) · [Offline kit](https://utopian-yuan.github.io/ai-app-engineering/books/AAE-01.zip)

</div>

| **The book** | **The practice workspace** |
| :---: | :---: |
| [<img src="images/cover.png" width="168" alt="AI Application Engineering, first edition">](book/目录.md) | [<img src="docs/images/bid/review.png" width="446" alt="The evidence check rejects an unsupported date">](examples/bid-study/README.md) |
| Yuan Mengwei · 39 chapters and a prologue | Local single-user app with synthetic documents |
| [Start reading](book/00.md) · [Contents](book/目录.md) | [Run locally](examples/bid-study/README.md) · [Project map](project/chapter-map.md) |

The second page of an amendment is missing. A model guesses a deadline. Who may change the reminder, and how can another developer prove what happened if the receipt is lost? Follow this decision from a prototype to an API, a transaction, a model-assisted review and a handover.

The book and labs are in Simplified Chinese. The first edition (AAE-01) contains 313 sections. The [second edition](docs/planning/README.md) is a proposal. Use the first edition's chapter numbers to select exercises.

## One project, three perspectives

- [From AI Fundamentals to Agent Engineering](https://github.com/utopian-yuan/llm-agent-book) explores how models retrieve evidence and use tools.
- [Ontology Engineering](https://github.com/utopian-yuan/ontology-book) explains how to model identity, provenance, rules and authority.
- [AI Application Engineering](book/目录.md) takes a developer through requirements, implementation, testing and operations. The [shared bidding platform](https://github.com/utopian-yuan/ontology-bid) is maintained independently. [Compare a concrete example](project/cases/contract-review.md).

## Learn by building

Start with [the paper exercise](docs/chapters/bid/samples.md). Frontend or backend developers can follow a save through chapters 7–10. Experienced teams can start with evidence, approvals and recovery in chapters 20 and 26–29. Use the [handover checklist](docs/guide/handover.md) before the two final assignments.

```sh
python3 lab.py guide 7
python3 lab.py start 7 ../exercise-07
python3 lab.py project 26
```

[Lab instructions](examples/lab/README.md) · [Stage source](examples/bid-study/STAGES.md) · [Guides](guides/README.md) · [Test scope](docs/guide/verification.md)

The teaching stack uses React, TypeScript, Vite, Python and FastAPI with SQLite or PostgreSQL. Fixed model responses are the default. Online model calls require a separate opt-in. Use only synthetic data on a local machine. Team features include independent exercises and design tasks.

## Contents in Chinese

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

## Participate

[Issues](https://github.com/utopian-yuan/ai-app-engineering/issues) · [Contributing](CONTRIBUTING.md) · [Sources](references/README.md) · [VENAEON](https://www.venaeon.com/#overview)

## License

The original book text and source code in this repository are available under the [MIT License](LICENSE). Include the copyright and permission notices in copies or substantial portions. See [NOTICE](NOTICE) for attribution. Third-party material and linked projects retain their own terms.
