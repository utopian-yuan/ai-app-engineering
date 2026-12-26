# 第四篇初稿复核记录

> 此页记录分篇初稿的检查范围，保留当时的编号与环境。整合版请看[当前验证记录](../../../guide/verification.md)。

本页供编校与后续实装复验。正文从[第 15 章](15.md)开始。按[协作约定](../WRITING.md)核对九篇 39 章大纲第 5～9、25～30 页。以 Word 中的显式分页和章号定位，6 个章名、47 个节号和标题逐项一致。学校按[共用材料](../samples.md)和第 13 章 M2、R2 版本 2 开始交接。人员、构造合同、十页故障样本、学校公告分开使用。

## 本次验证范围

参考相邻 `ontology-bid` 本地开发工作区，未以发布版或验收版引用。查阅时 `docs/development/first-slice.md` 标为 `0.1.0.dev0`，定向复核时 `pyproject.toml` 为 `0.1.0.dev1`。工作区在并行开发。定向测试前后，`bid/` 与 `tests/` 下 56 个 Python、SQL、HTML、Turtle、RQ 文件的合并 SHA-256 均为 `6e23f8a8752005e3f47262d68279838fce25bdbb4b986348709afa2137fcab5c`。计算顺序为相对路径排序，每项依次取 UTF-8 路径、零字节、原始内容、零字节。该摘要仅供核对本次样本，不等同于 Git 版本。

使用 CPython 3.13.9、pypdf 6.21.4、ReportLab 4.5.1、Poppler 26.07.0。仅运行内存测试、进程内 FastAPI 测试客户端和合成计算，未启动或变更用户服务，未使用已有业务库。正文内 3 段 Python 均已原样取出复跑。以下 37 个定向测试全部通过，按各章用途归组，每个测试仅计一次。

| 章 | 走查所得 | 后续要另验 |
| --- | --- | --- |
| [15](15.md) | 登录、过期、退出、角色与旧表单。草稿归属和版本分支另做内存推演 | 学校工具的迁移、找回、停用、多设备、长编辑与真实提交 |
| [16](16.md) | 练习法人和包隔离、旧报告与受限原件。纸笔模型四个时点各 48 格，允许数 10、12、13、10 | 同名学校项目、视频授权、缓存、批量导出和模型数据出口 |
| [17](17.md) | 两页合同、错附稿、物理移页和未知页。五页解析中位数一次 3.65 毫秒，另次 3.85 毫秒，跟踪峰值约 248 KiB | 长列表浏览器性能、分片、真实扫描及 OCR、表格和视频 |
| [18](18.md) | 现有请求重放与补证快照。J8 另以 Python 模拟，结果 9 页或 7 页。内存 SQLite 演算了同事务回滚、代次和唯一用量 | 独立工作进程、消息代理、失联接管、撤权竞态和服务商实际账单 |
| [19](19.md) | 空内存库、三份原件、商务与观察员权限、无包治理及撤权。人员按核准编号 7 分、补齐 8 分 | 人员纠错界面、通用知识治理、带持久卷的独立部署与交接 |
| [20](20.md) | 固定原句、手工三维向量与台账补齐，按编号实际重读合成原件。第二问四组可用名单依次为 AC、C、A、AC | 真正的向量模型、重排器、生成和引用质量、索引重建、端到端时延及费用 |

## 无项目入口的区别

仅调用 `projects.material_action` 并给不存在的包，会在访问采购包时返回 403。随后核对到本地新增的 `knowledge_only` 路径，已按此更新第 19、20 章。用 `preview_app(Database(), knowledge_only=True)` 的独立测试会话，依次导入、逐份审核、发布 A/B/C、允许内部引用。商务检索“教学平台”只得 B。三份加入个人引用后撤销 A 的内部许可，A 的 PDF 和页图均返回 403，台账摘要仍在。撤回 B 的发布，商务台账剩 A、C，个人有效引用仅 C。再授权 A 不自动恢复旧引用。前后 `packages` 均为零行。只检查了 CLI 帮助和进程内路由，未启动监听端口。独立知识中心产品的上线、交付和客户验收没有据此推定。

<details>
<summary>在相邻练习根目录激活已有测试环境后，按章复现定向测试</summary>

```sh
# 第 15 章，5 例
python -B -m unittest -v \
  tests.test_workflow.WorkflowTests.test_logout_and_expiry \
  tests.test_web.WebTests.test_session_errors \
  tests.test_web.WebTests.test_new_group_role_user_and_reader \
  tests.test_web.WebTests.test_switch_invalidates_forms_and_access \
  tests.test_web.WebTests.test_same_origin_form_submission

# 第 16 章，6 例
python -B -m unittest -v \
  tests.test_workflow.WorkflowTests.test_deny_logged_after_rollback \
  tests.test_workflow.WorkflowTests.test_cross_company_report_isolation \
  tests.test_workflow.WorkflowTests.test_changes_do_not_touch_other_package \
  tests.test_workflow.WorkflowTests.test_old_reports_retained_after_change_and_withdrawal \
  tests.test_sources.SourceTests.test_preview_pages_recheck_permissions \
  tests.test_web.WebTests.test_same_company_label_in_another_group

# 第 17 章，5 例
python -B -m unittest -v \
  tests.test_papers.PaperTests.test_physical_delete_reorder_and_copy \
  tests.test_papers.PaperTests.test_wrong_signature_conflict_and_missing \
  tests.test_papers.PaperTests.test_bad_inputs \
  tests.test_sources.SourceTests.test_conflicting_identity_and_missing_proof \
  tests.test_sources.SourceTests.test_contract_ingest_replay_search_governance_and_page_order

# 第 18 章，3 例
python -B -m unittest -v \
  tests.test_workflow.WorkflowTests.test_replay_and_concurrency \
  tests.test_sources.SourceTests.test_edition_checks_are_idempotent_and_never_a_receipt \
  tests.test_corrections.CorrectionTests.test_restoring_snapshot_preserves_handoff

# 第 19 章，12 例
python -B -m unittest -v \
  tests.test_rules.TeamTests.test_roles_need_business_confirmation \
  tests.test_rules.TeamTests.test_same_person_same_name_and_missing_proof \
  tests.test_rules.RuleTests.test_no_substring_inference \
  tests.test_rules.RuleTests.test_revocation_and_publication \
  tests.test_workflow.WorkflowTests.test_withdrawn_contract_does_not_regain_grant \
  tests.test_sources.SourceTests.test_matrix_distinguishes_knowledge_attachment_and_grant \
  tests.test_semantic.GraphTests.test_both_rule_sources_and_scope \
  tests.test_semantic.GraphTests.test_wrong_attachment_and_forged_links \
  tests.test_semantic.GraphTests.test_revocation_never_reuses_old_report \
  tests.test_knowledge.KnowledgeTests.test_empty_project_ledger_and_private_list \
  tests.test_knowledge.KnowledgeTests.test_revocation_enforced_on_all_original_routes \
  tests.test_knowledge.KnowledgeTests.test_roles_switch_and_upload_identity

# 第 20 章，6 例
python -B -m unittest -v \
  tests.test_rules.RuleTests.test_change \
  tests.test_rules.RuleTests.test_denial_and_score_cap \
  tests.test_papers.PaperTests.test_all_revisions_from_pdf \
  tests.test_papers.PaperTests.test_denied_phrase_can_leave_score_unchanged \
  tests.test_papers.PaperTests.test_no_replacement_of_evidence_by_grant \
  tests.test_workflow.WorkflowTests.test_independent_mode_never_consults_knowledge
```

</details>

<details>
<summary>第 17、20 章的测量口径与复算</summary>

第 17 章的 32 页预览样本由 `make_pdf(attachments(contracts(CTX.bidder, CTX.company_code)[0]) * 16)` 生成，`CTX` 来自 `tests.test_rules`。分别调用一次 `render_page(pdf, 1)` 和顺序调用第 1 至 32 页，统计返回的 `body` 字节总数和经过时间。列表用 `json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode()` 计字节。预览不含网络、鉴权和浏览器解码。

第 20 章先执行正文里的 Python，再接下列代码。第 1 问核服务原句，第 2 问对本次取回的原件按固定授权核对。参考答案来自手工逐份清点。第一问四组回读中位数依次约 5.15、1.67、1.68、1.67 毫秒，第二问约 5.15、3.32、3.32、5.04 毫秒。只比较本次函数边界，机器和版本变化后应另记。

```python
from bid.examples import make_pdf, contracts, attachments
from bid.source_format import parse_contract
from tests.test_rules import CTX
from bid.rules import Grant, Permit, CURRENT, assess
from time import perf_counter
from statistics import median
pdfs = {c.number: make_pdf(attachments(c)) for c in contracts(CTX.bidder, CTX.company_code)}

def read_evidence(q, rows):
    found = []
    for i in rows:
        obj, body, stamp = parse_contract(pdfs[i], CTX.bidder, CTX.company_code)
        assert (obj.number, body, stamp, obj.scope) == (i, 1, 2, scope[i])
        found.append(obj)
    if q == 1:
        return [c.number for c in found if "教学平台" in c.scope]
    permits = tuple(Permit(CTX, c, Grant.ALLOWED) for c in found)
    return assess(CTX, CURRENT, permits)["candidates"]

for q in (1, 2):
    for group in retrieve(q, "ABC"):
        answer = read_evidence(q, group)
        times = []
        for _ in range(11):
            start = perf_counter()
            result = read_evidence(q, group)
            times.append((perf_counter() - start) * 1000)
            assert result == answer
        print(q, "".join(group), "".join(answer), len(group) * 2, round(median(times), 2))
```

</details>

后续以落定的练习版本重核入口和文件格式。建议让第二位读者先交无权限名单及故障恢复记录，再看参考答案，分别记录产品、教程和独立完成情况。
