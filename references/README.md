# 资料来源与核对方法

[版本对照](../project/version-map.md) · [实战边界](../project/verification/README.md) · [书稿校对](../WRITING.md)

核对一个技术结论时先找同版原文或规范，再读运行版本与测试。网页随时间变化，复核时记下链接、段落、发布日期、查阅日、适用版本和本机反例。这里收录书中引用入口，不表示本次对所有外部网页重新实测。

| 问题 | 原始入口 | 用什么材料查 |
| --- | --- | --- |
| 公告在不同日期有哪些有效条款 | [广州原公告](https://www.ccgp.gov.cn/cggg/dfgg/gkzb/202509/t20250910_25328363.htm)与[更正](https://www.ccgp.gov.cn/cggg/dfgg/gzgg/202509/t20250930_25469288.htm) | [第 2 章](../book/part-01/02.md)及[共用材料](../docs/chapters/bid/samples.md) |
| 时间、证据与可执行规则 | [本体工程](https://github.com/utopian-yuan/ontology-book) | [三书对应](../project/chapter-map.md)中各章固定版本 |
| 候选、引用和工具行动 | [从 AI 基础到 Agent 工程](https://github.com/utopian-yuan/llm-agent-book) | [版本与范围](../project/version-map.md) |
| 字段为空和缺失有何差别 | [JSON Schema](https://json-schema.org/understanding-json-schema/reference/null) · [Pydantic](https://docs.pydantic.dev/latest/concepts/strict_mode/) | [候选校验](../book/part-03/12.md) |
| 依赖与本地行为如何核实 | [Python 锁](../examples/bid-study/requirements.lock) · [前端锁](../examples/bid-study/web/package-lock.json) | [检查入口](../examples/lab/README.md)与[历史复验](../docs/guide/verification.md) |
| 测试与试装 | [pytest](https://docs.pytest.org/en/stable/how-to/parametrize.html) · [Vitest](https://vitest.dev/guide/) · [Docker](https://docs.docker.com/compose/how-tos/networking/) | [全书测试](../book/part-07/31.md)与[试装步骤](../examples/bid-study/DELIVERY.md) |

学校、合同、人员、报价、模拟费用及授权均按各题给定条件复算。真实采购、客户文件、模型账单与外部平台回执均不在这些样本的证明范围内。
