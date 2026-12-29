# 产品对照核对记录

[查版本](../version-map.md) · [查实验](../../examples/实验路线.md) · [书仓出版复核与整合版记录](../../docs/guide/verification.md)

本次核对公开提交、文件入口与示例的条件。dev5 的工作台、数据库和模型均未在本次书仓发布时运行。引用产品输出时，以[原版验证记录](https://github.com/utopian-yuan/ontology-bid/blob/97d8deb8865fab24ed0e5a7554e960bd0923b236/docs/development/agent-dev5.md)为来源。教学测试验证当前仓库，不能代替产品验收。

| 选定条件 | 教学复算入口 | 核对对象 |
| --- | --- | --- |
| 已写入后丢回包 | python lab.py case notice | 旧号回执、迟到建议与历史视图 |
| 错附与缺页 | python lab.py case contract-review | 两项不同错误和页码，不可读页单列 |
| 批准后失联 | python lab.py case agent | SQLite 重新打开，按原计划查到唯一待办 |
| 账目与恢复 | python lab.py case delivery | 合成费用、撤权和业务单记录，部署另验 |

复查时记录书版与产品提交、样本主体和稿次、操作身份、预期、可见输出、失败时保留的证据、复核人和限制。若结果不同，先核对稿次与授权，再核对规则与实现。
