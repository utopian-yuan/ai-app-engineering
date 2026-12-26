# 第六篇走查记录

> 此页记录分篇初稿的检查范围，保留当时的编号与环境。整合版请看[当前验证记录](../../../guide/verification.md)。

2026 年 12 月 26 日，初稿范围为 [26](26.md)、[27](27.md)、[28](28.md)、[29](29.md)。已用九篇 39 章 Word 大纲的显式分页读取第 5～9、36～39 页，逐项比对 4 个章名、32 个节号及节名、章末四项和相对链接。两份学校外部稿与 T1 取自[共用材料](../samples.md)，另对照相邻 `llm-agent-book/examples/README.md` 的纸笔练习。

## 取材快照

相邻 `ontology-bid` 为本地开发工作区，未将其视为发布版。走查时 `pyproject.toml` 声明 `0.1.0.dev1`，`docs/development/first-slice.md` 仍写 `0.1.0.dev0`。下列结果按当次实际读取的源码和测试记录。版本冻结后需复验。涉及工程的脚本使用原有 Python 3.13.9、pypdf 6.21.4、ReportLab 4.5.1。两段独立标准库练习使用 Python 3.12.16。

源码定位均相对该工程根目录。下表附走查时文件的 SHA-256 前 16 位，便于辨别本地改动。这些值不能替代正式发布版本。

| 核对位置 | 文件与摘要前缀 |
| --- | --- |
| 合同样稿和逐页读取 | `bid/examples.py` · `02a2279816f37fbd`，`bid/papers.py` · `4303f4e71ac5b326` |
| 核分和报告 | `bid/review.py` · `632b47cd7f848a5a`，`bid/reports.py` · `3a99a075beb640f8` |
| 分派、复核和交付稿比对 | `bid/corrections.py` · `3ef456faf4c5b6b5`，`bid/editions.py` · `a30661b10d83e50f` |
| 表单与交付稿反例 | `tests/test_corrections.py` · `5c6916bf4ddc1d17`，`tests/test_sources.py` · `f84472b11b8d6ec9` |

## 已做的核对

在相邻工程原有虚拟环境以内存数据库、进程内测试客户端和合成 PDF 做定向验证。未启动服务或访问实际业务数据库。下列测试合计 37 项通过，依次为规则 7、PDF 12、工作流 9、补证 6、候选交付稿 3。未跑全部工程测试。

```sh
python -B -m bid demo
python -B -m unittest tests.test_rules tests.test_papers tests.test_workflow tests.test_corrections \
  tests.test_sources.SourceTests.test_edition_checks_are_idempotent_and_never_a_receipt \
  tests.test_sources.SourceTests.test_edition_check_rejects_wrong_mode_stale_or_incomplete \
  tests.test_sources.SourceTests.test_edition_check_detects_changed_review_blob
```

从 Markdown 取出 5 段 Python、命令行审查管道及交付稿定向测试复跑，另检查 JSON 示例可解析。可执行部分与纸面题分开记录。

| 章 | 本轮能复现的结果 | 尚待验证 |
| --- | --- | --- |
| 26 | 合成错附稿 5 页。A 缺证定位 1，B 错附关联 1、2、3，C 关联 1、4、5。平台练习在有效许可下文件分与授权核实分依次为 8/8、2/2、4/4、2/2。相同错附稿独立入口为 2/0。错误主体编号被拒。人工核准人员标识的算例为 7，增补后为 8。 | 未进行空环境安装。独立产品收件至复核、两种产品同授权条件的对照、任意外部版式与模型能力须另验。 |
| 27 | 测试表单重复分派同一报告给 `clerk` 两次，补证单和处理记录均从 0 到 1 再到 1。 | P1、K1 和工具契约均为教学设计。须在接入后核实未批、换稿、超时、重放与越权时的动作及费用。 |
| 28 | 独立 SQLite 内存脚本在事务提交后模拟断线，连续恢复均得 F1、F2。T2 新增 G1、G2，T1 仍两条。将异常移入事务得到空记录并转人工。 | 未接 Agent，未做真实断网、进程重启、多人接管或三种方案的性能与费用比较。需用持久库、实际运行记录和独立计量复验。 |
| 29 | 合成补正 PDF 抽去物理第 3 页后，两项分值均从 4 降到 2，C 改在 3、4 页。表单补证和候选稿逐字节比对有定向测试。内存 ZIP 练习检出缺件、多件、同名换版与重复路径。 | V-E、K-E、G7、齐 1、齐 2、放 1、放 2 和 SIM 系列均为拟制条件。未播放真实视频，未进行实际签章、企业放行、外部递交或客户验收。 |

## 跨章复验

学校原稿的 F1、F2 是 T1 内的意见号。第 29 章的授权、具体岗位和模拟回执仅在齐件变式生效。第 30 章可沿用 P 包 1、G7、齐 1 的一处历史引用和齐 2 的两处当前引用。第 22 章甲公司自制视频和合同 A、B、C 均不能补齐本例的乙公司视频。

产品验收还需固定软件包、权限和实件，在独立环境核对。教程复验还需另一位读者从空环境按文中路径接手。学习验收另换一份未见过的材料，观察能否独立找到未查范围、控制重复写入并从凭证追到原件。三项均未以本次样本走查代替。
