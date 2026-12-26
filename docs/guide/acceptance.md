# 用七张验收卡追到工作台

[第 2 章](../chapters/bid/part-01/02.md) · [共用材料](../chapters/bid/samples.md) · [启动步骤](../../examples/bid-study/README.md) · [接口测试](../../examples/bid-study/tests/test_review.py) · [浏览器测试](../../examples/bid-study/tests/browser.py)

![四步复核。收到更正，核实改期，补页，核准日期。第三步仍保持暂停。](../images/bid/decision.png)

[浅色图源](../images/bid/decision.html) · [深色图源](../images/bid/decision-dark.html) · [附交班题的打印版](../images/bid/decision-full.html)。下载 HTML 可在本机离线打开。

先初始化一个新项目。每次停下来都读三项，手上有哪几页、最近决定来自哪页、站内提醒指向哪天。按表末列在配套目录运行 `python -m pytest -q tests/test_review.py -k ac03`，换掉最后的用例号即可复验其他行。

| 验收卡 | 需求与入口 | 应观察到的差异 | 直接检查的位置 | 选取测试 |
| --- | --- | --- | --- | --- |
| AC01 | N1，M1 先核 R1 | 确认交视频，仍提示复查正文和附件。B2 不构成前置条件 | [决定规则](../../examples/bid-study/api/domain.py)、[文案](../../examples/bid-study/web/src/App.tsx) | `ac01` |
| AC02 | N2，分析 R2 | 候选写 19 日，提醒仍按 A1 的 12 日。没有新增决定 | [固定回放和证据校验](../../examples/bid-study/api/analysis.py) | `ac02` |
| AC03 | N2，确认改期后刷新 | D1 暂停，B1 有出处，仍需 B2。断线可回查，重送无重复 | [保存与回执](../../examples/bid-study/api/store.py)、[浏览器断线](../../examples/bid-study/tests/browser.py) | `ac03` |
| AC04 | N2，收到 B2 后先停 | 先保持暂停，拒绝 19 日，确认 18 日才启用。D1 原记录仍在 | [状态投影](../../examples/bid-study/api/domain.py)、[交互](../../examples/bid-study/web/src/model.ts) | `ac04` |
| AC05 | N3，查 R3 和 6 月 4 日 | R3 仍指 A2。查早期快照只有 A1、A2，R2 仍是原时间 | [固定观察日接口](../../examples/bid-study/api/main.py) | `ac05` |
| AC06 | N4，旧分析晚到 | 发起时冻结 M1，D2 之后收到的旧结果标为迟到，仅留档 | [分析完成逻辑](../../examples/bid-study/api/analysis.py) | `ac06` |
| AC07 | N4，混入另一项目的包 1 | 两边都有 B1，明确标出的来源不匹配会被拒绝，两边完整历史不变 | [来源校验](../../examples/bid-study/api/main.py) | `ac07` |

## 不能只靠点页面复验的三件事

- **AC05** 在项目地址对应的 `/api/projects/{项目号}/lots/1/as-of/2026-06-04` 读固定观察日。这里只提供这一道历史题。第 10 章的 SQL 实验才区分任意观察日和记录上限。
- **AC06** 启动请求另加 `"defer":true` 和 `"example":"missing"`。在 D2 之后调用 `POST /api/analyses/{请求号}/complete?project={项目号}`。再完成一次，历史仍只有一笔建议。用自动化测试可以精确控制先后顺序。
- **AC07** 页面只会选当前项目的固定页。测试直接向接口提交另一个项目号。这验证的是调用参数与目标一致性。正式平台仍须从可信身份、实际原件归属和当前许可做服务端判定。

## 换样过关

把“拿到 B2”提前到“核实改期”之前。确认新日期可以从 D0 直接发生，不能硬把修订号 3 当成业务条件。再从两个窗口提交同一基础修订号的不同命令。运行 `python -m pytest -q tests/test_review.py -k 'competing or stale'`，检查两个请求只有一笔能推进决定。
