# AI 应用工程

**从需求到交付，构建完整的 AI 应用与企业系统。**

本项目面向有基础编程能力、希望独立完成系统开发的读者。我们将围绕完整项目，从需求分析和产品设计出发，逐步完成前后端、数据库、账号与权限、管理后台、业务流程、Agent 功能、测试和部署。

每一章讲清楚要解决的问题、设计取舍、实现过程和验收方法，并提供对应的代码版本。你将亲手处理多角色协作、数据隔离、资源配额、异步任务、失败恢复和运行监控等实际问题。

教程从一个人能够维护的规模起步，随着业务需求逐步完善，帮助你掌握开发独立产品和交付企业系统的能力。

[课程目录](docs/README.md) · [从第 1 章开始](docs/chapters/01-requirements.md) · [配套源码](examples/meeting-actions/) · [参与编写](CONTRIBUTING.md)

## 从一句会议记录开始

> 陈禾周四下班前把试用名单发给客服组。要不要开放华南区试用，下次会上再定。

假如 AI 从这两句话里提取出两条待办，你会让系统直接分派给同事吗？

《AI 应用工程：从需求到交付》用一个小案例把问题拆开。第一句有负责人和交付物，第二句的决策还没做。**会议行动项助手**要让记录人能回看原话、修正建议，只有经过确认的事项才能进入待办清单。以后接入真实模型、增加组织协作、处理任务重试，都要保住这条规则。

## 当前进度

教程及配套源码持续建设中。公共主线规划 16 章，另有 3 个商业化选学模块。前两章已提供正文、示例与验收步骤。其余章节可在[课程目录](docs/README.md)查看学习目标和验收场景。

| 章节 | 动手任务 | 章节版本 |
| --- | --- | --- |
| [01 需求分析](docs/chapters/01-requirements.md) | 把“帮我整理待办”写成可测试的业务规则 | [ch01](https://github.com/utopian-yuan/ai-app-engineering/tree/ch01) |
| [02 产品设计](docs/chapters/02-product-design.md) | 把业务规则接到复核页，亲手修正和确认建议 | [ch02](https://github.com/utopian-yuan/ai-app-engineering/tree/ch02) |

## 在本地试一次

**只需浏览器。** [下载第 2 章示例与教程](https://github.com/utopian-yuan/ai-app-engineering/archive/refs/tags/ch02.zip)，解压后打开 `examples/meeting-actions/index.html`。修正第一条建议，确认后忽略第二条。页面应该显示已处理 2 条建议，清单中只有 1 条待办。

示例使用固定的建议数据，无需模型密钥。刷新会重置进度。真实模型、服务端存储和多用户协作安排在后续章节。

<details>
<summary>查看复核页截图</summary>

![会议行动项助手展示原话、复核表单与待办清单](docs/images/meeting-review.png)

</details>

**运行验收测试。** 安装 Git 和 Node.js 22 或更高版本后，执行以下命令，无需安装第三方依赖。

```sh
git clone https://github.com/utopian-yuan/ai-app-engineering.git
cd ai-app-engineering
node --test examples/meeting-actions/review.test.js
```

预期 6 项通过、0 项失败。也可以查看 [GitHub Actions 测试记录](https://github.com/utopian-yuan/ai-app-engineering/actions/workflows/check.yml)。

## 按目标选择路线

| 你想做的系统 | 先学什么 | 交付时重点检查什么 |
| --- | --- | --- |
| 独立产品 | 需求、交互、前后端、数据、账号 | 一个人能否发布更新、恢复数据和处理失败 |
| 企业内部系统 | 组织、权限、业务流程、审计、管理后台 | 员工调岗或离职后，谁还能查看与处理数据 |
| 业务平台 | 角色协作、权益配额、异步任务、监控 | 高峰期能否限制用量，失败后能否安全重试 |
| Agent 应用 | 工具权限、人工确认、效果评测 | 当模型理解错、超时或重复请求时，系统如何处理 |

[公共主线](docs/README.md)贯穿需求、设计、实现、测试和运维。企业内部系统可以直接沿主线走到交付。做商业产品时，再按需选学[订阅、支付与用量计费](docs/extensions.md)。

## 按专题阅读

- [《AI 应用工程·数据库篇》](docs/README.md#数据与业务流程) · 如何从两条建议推导出表关系和写入约束
- [《AI 应用工程·权限篇》](docs/README.md#身份权限与后台) · 如何限制一个人可以看到和修改的内容
- [《AI 应用工程·Agent 篇》](docs/README.md#agent-与异步任务) · 如何让模型使用工具，并为失败留出恢复路径
- [《AI 应用工程·交付篇》](docs/README.md#测试与交付) · 如何证明系统能上线、能监控、能恢复

专题入口指向课程目录，尚在规划的章节会标明交付目标。每章完成后都可以从对应的 Git 标签取到当时的源码。
