# 先选版本，再做比较

| 材料 | 固定版本 | 复现边界 |
| --- | --- | --- |
| 应用工程第一版 | AAE-01，序章及九篇 39 章 | [阶段源码](../examples/bid-study/STAGES.md)、整合版与独立实验分开 |
| 应用工程第二版 | [47 章设计稿](../docs/planning/README.md) | V0.1～V4.x 是规划，未当作已发布的源码标签 |
| [从 AI 基础到 Agent 工程](https://github.com/utopian-yuan/llm-agent-book/tree/651048c5b2d4aeac230155ada265d0409da941b1) | 651048c，八篇 44 章 | 对读公开合订试读本，按原题权限 |
| [本体工程](https://github.com/utopian-yuan/ontology-book/tree/46318c60fc083fdce9445dd1ec2971280c2234b4) | 46318c6，双册版 | 对读表默认用 01 册七篇 39 章，02 册独立编号 |
| [ontology-bid](https://github.com/utopian-yuan/ontology-bid/tree/97d8deb8865fab24ed0e5a7554e960bd0923b236) | 97d8deb，0.1.0.dev5 | 同版产品说明、代码和测试，模拟行为按手册判断 |

第一版正文引用的产品早期片段保留当时讲解语境。项目对照页另外标出当前选取的 dev5 入口。旧片段若与接口有差异，先看同一提交中的测试和说明，再在独立分支验证适配。

升级对照表时先记录改变的接口、输入与结果。核对 commit、各章入口和实验后再更新清单。保留旧版对照和未解决差异，避免较新的截图替代旧版实测记录。
