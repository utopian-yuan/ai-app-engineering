# 第 15～39 章的独立实验

[工作台](README.md) · [测试源码](tests/test_labs.py) · [术语与样本边界](../../docs/guide/cases.md)

按[安装步骤](README.md)进入 `examples/bid-study` 并激活 Python 3.13 虚拟环境。下列命令只需安装 Python 锁文件，不依赖网页、模型密钥或相邻仓库。在本目录执行 `python -m pytest -q tests/test_labs.py` 可复验全部规则。每次只改一项输入，先写预期再运行。

| 章 | 运行入口 | 可核查的结果 | 还要由你交付什么 |
| --- | --- | --- | --- |
| 15、16 | `python -m pytest -q tests/test_labs.py -k cross_scope` | 换包、到期或生成期间撤权时材料不能流入回答 | 登录与停用、草稿归属、多角色服务端权限 |
| 17、18 | `python -m labs.review` | 合成 PDF 第 3 页无文字时保留未读页，重查 T1 返回原意见 | 文件存储、扫描识别、可恢复任务与状态提示 |
| 19、20 | `python -m labs.evidence` | 向量前两份为 B、A。全台账核对可用 A、C | 台账审批、真实索引更新、生成与可见范围评测 |
| 21、22 | `python -m pytest -q tests/test_labs.py -k signed` | 当前附件能证明几分与已获使用许可几分可以不同 | 立项确认、分工、退回和版本冲突界面 |
| 23～25 | `python -m labs.files` | 在 `.local/office/` 生成可编辑的 Word 和 Excel，回读并重算 10000.01 元 | 在编辑器改稿，复核打印件、公式结果、批准与出包 |
| 26～29 | `python -m pytest -q tests/test_labs.py -k 'pdf or approval'` | 缺件和错附、同分不同处置、无审批不能建单、断开重开只有一单 | 实际工具接入、接手权限、异步调度、整包检查 |
| 30～33 | `python -m pytest -q tests/test_labs.py -k 'impact or metrics'` | 当前一条响应两处引用，历史一处。重复预测去重后复算两个分母 | 研发任务拆分、界面联调、独立标注与风险测试 |
| 34～37 | `python -m labs.handoff`，再按[试装手册](DELIVERY.md)操作 | 事件汇总 34 点，甲实际调用 26 点。另查重启与数据库还原 | 额度并发、权限变化、监控告警、客户环境交接 |
| 38、39 | 交卷后再看章末折叠的测试 | 只提供原题的最小规则断言 | 换样、批量授权、完整迁移回退和自己能安装的版本 |

## 读源码的顺序

- [evidence.py](labs/evidence.py) 中 `candidates` 先限范围再排序，`census` 逐份判断。生成器用原样复制的函数代替，手工向量只为了能算清漏项原因。
- [files.py](labs/files.py) 生成真实的 DOCX、XLSX，检查约定的段落和单元格，使用 Decimal 重算。为避免误覆盖，输出目录非空时停止。把目录另存后可重做。
- [review.py](labs/review.py) 现场生成并读取五页固定格式 PDF。A、B、C 是合成合同编号，SIGNED 为教学标记。程序不鉴别真实签章，不处理外部 PDF。提案按确定规则生成，审批角色由测试指定，SQLite 保存结果。
- [handoff.py](labs/handoff.py) 把教学数据缩减到可独立验证的判断，输入中的授权、角色和资料归属由试题给出。实际服务必须自行读取可信记录。

## 复跑正文里的原始代码

仓库根目录执行 `examples/bid-study/.venv/bin/python -B scripts/check_stages.py`。它会在新的临时目录还原第 6～13 章，并运行第 18、20、21、22、23、24、25、28、29、30、32、33、35 章中指定的独立 Python 实验。需先安装整合版 Python 和前端依赖。第 10 章的 PostgreSQL 实操另按[阶段说明](STAGES.md)完成。

书中引用 `ontology-bid` 的段落是开发过程对照。涉及 `bid.*` 或首期专有测试模块的片段需自备对应开发版。上表是本仓库提供的独立路径，未打包另一套系统的私有工作区、业务文件或运行数据。
