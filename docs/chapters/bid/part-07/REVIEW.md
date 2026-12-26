# 第七篇走查记录

> 此页记录分篇初稿的检查范围，保留当时的编号与环境。整合版请看[当前验证记录](../../../guide/verification.md)。

2026 年 12 月 26 日，初稿范围为 [第 30 章](30.md)、[第 31 章](31.md)、[第 32 章](32.md)、[第 33 章](33.md)。按[协作约定](../WRITING.md)读取九篇 39 章评审稿显式分页中的第 5～9、40～43 页，逐项核对四个章名、32 个节号与标题、章末四项和本地相对链接。稿件使用[共用材料](../samples.md)，并与[第 25 章报价](../part-05/25.md)、[第 28 章 T1](../part-06/28.md)、[第 29 章齐件卡与 M2](../part-06/29.md)和[第 34 章管理后台](../part-08/34.md)对照。

## 首期合同工程的证据

只读核对相邻 `ontology-bid` 未提交的开发工作区。取材时 `docs/development/first-slice.md` 写 `0.1.0.dev0`，`pyproject.toml` 声明 `0.1.0.dev1`。两者不能用来指认已发布的软件。工作区写作期间有变化，以下按本次定向合测记录。

- 本地时间 12:49:23 至 12:49:32，Python 3.13.9、SQLite 3.51.0、pypdf 6.21.4、ReportLab 4.5.1。关闭字节码写入，使用新建的内存库、合成 PDF 和进程内测试客户端，禁止打开落盘数据库、写文件、启动子进程或连服务。
- 读取 `bid/` 下的 `.py .html .sql .ttl .rq .css .svg`、`tests/*.py` 和 `pyproject.toml`，共 59 个文件。按相对路径排序，每项依次拼接 UTF-8 路径、一个零字节与文件 SHA-256 的 32 字节原值，整体再取 SHA-256。测试前后均为 `5c8c9b7da07c3baade5f816abf039474db7b1b545a15431906d6143f6796c46f`。这是本次核对范围的指纹，后续冻结版本仍需复验。
- 定向 41 项全部通过。规则与人员 7、PDF 12、组合 1、工作流 7、补证 3、来源与矩阵 5、Web 6。组合项含 448 份 PDF 和 7,168 组判断，未另计为 7,168 条测试。未执行全工程测试。
- 另在内存测试客户端复查补正稿。撤 A 前原件 200，撤后旧表单 409、原件入口 403。拒绝体未见 PDF 字节、示例采购人“南园学校”或主体编号前缀。原报告数仍为 1，报告编号、依据修订号、原件摘要及结论字段不变，拒绝事件增 1。检查限于所列字段。

以下为相同测试选择器在练习副本根目录的复核命令。使用具备 Web 与测试依赖的环境。

```sh
python -B -m unittest -v \
  tests.test_corrections.CorrectionTests.test_handoff_return_resubmit_and_sign \
  tests.test_corrections.CorrectionTests.test_older_authorization_cannot_be_signed \
  tests.test_corrections.CorrectionTests.test_restoring_snapshot_preserves_handoff \
  tests.test_matrix \
  tests.test_papers \
  tests.test_rules \
  tests.test_sources.SourceTests.test_edition_check_rejects_wrong_mode_stale_or_incomplete \
  tests.test_sources.SourceTests.test_edition_checks_are_idempotent_and_never_a_receipt \
  tests.test_sources.SourceTests.test_matrix_distinguishes_knowledge_attachment_and_grant \
  tests.test_sources.SourceTests.test_preview_role_boundaries \
  tests.test_sources.SourceTests.test_real_assembly_is_not_yet_a_review \
  tests.test_web.WebTests.test_independent_uses_uploaded_file_not_name \
  tests.test_web.WebTests.test_new_group_role_user_and_reader \
  tests.test_web.WebTests.test_same_origin_form_submission \
  tests.test_web.WebTests.test_session_errors \
  tests.test_web.WebTests.test_switch_invalidates_forms_and_access \
  tests.test_web.WebTests.test_withdraw_while_composing \
  tests.test_workflow.WorkflowTests.test_changes_do_not_touch_other_package \
  tests.test_workflow.WorkflowTests.test_cross_company_report_isolation \
  tests.test_workflow.WorkflowTests.test_deny_logged_after_rollback \
  tests.test_workflow.WorkflowTests.test_independent_mode_never_consults_knowledge \
  tests.test_workflow.WorkflowTests.test_logout_and_expiry \
  tests.test_workflow.WorkflowTests.test_old_reports_retained_after_change_and_withdrawal \
  tests.test_workflow.WorkflowTests.test_replay_and_concurrency
```

## 正文练习与待验条件

| 章 | 本次实际复算 | 后续验收需补 |
| --- | --- | --- |
| 30 | 六行引用得到当前 1 条、2 处，历史 1 处。按响应覆盖时只剩 L2。仅按授权号判断能过首批但过不了 N1～N3。换版后旧版位置仅 L1、L3 | 真实引用保存和查询、合并迁移、迟到回复、跨主体使用与协作人时。未组织真实多 Agent 研发，工期是算例 |
| 31 | 从正文取出 Python 片段，pytest 8.4.2 在内存收集 6 项通过。临时改为起算当天不合格，仅当天用例失败。第 3 页按 A、B、A 切换，核实分 4、2、4，错误稿 A 指向 1、2 页，B 指向 1、3 页。合成 ZIP 正例通过，缺件、同名换件、夹带内部件和重名路径均被拦截 | Node 24.14.1 检查两段 JS 语法，并以 Node 断言运行状态逻辑，未运行 Vitest。Playwright 只给下载片段与整条路线，需实际前端、审批版、可播放视频及真实导出。数据库迁移、消息投递和长任务故障属验证设计 |
| 32 | 从相邻教材 `notice-versions` 读取 `guangzhou.ttl` 和 `as-of.rq`，在内存执行查询得到两个时点 2、4 项。报警 13 条去重后 12 项，命中 8，漏 E04、E08。配对记录 5/8、7/8，K2 退化，K4、K6、K7 改进，费用 20、32 分 | 标注、逐题答卷、调用、工具轨迹、工时及费用为假设。未调用模型、未建立真实留出集、未作产品发布决定。真实比较需要项目级留出、固定版本与预算、完整批次记录 |
| 33 | 合成观察表分别识别预期、待发内容越界、证据缺口与异常写入。用内存集合推演旧备份叠加撤 G7 和清 D33 两次，G9 与两稿保留。合同工程的拒绝另见上表之前的记录 | 学校场景的模型、工具批准、隔离解析、凭据替换、依赖升级、外部副本和恢复均需在指定版本与受控环境复验。未进行外发、实际恢复或生产安全验收 |

没有启动或更改相邻服务、业务库、Git 和 Word。正式收稿仍需有人从干净环境复现，并用未见材料独立交卷。读者练习结果、软件验证与客户签收分开记录。
