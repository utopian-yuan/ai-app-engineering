# 合同在库，为什么送审稿只得两分

[第 26 章](../../book/part-06/26.md) · [第 27 章](../../book/part-06/27.md) · [独立实验源码](../../examples/bid-study/labs/review.py)

只看交给审标人的一份 PDF。业绩表已经把 B 换成 A，企业库也有 A。现在要回答的第一问是“本稿的哪一页能证明 A”。先写下你准备交给商务的一句话，再做下面的练习。

## 先做书仓样本

装好[教学依赖](../../examples/bid-study/README.md)，在根目录运行 `python lab.py case contract-review`。打开 [test_pdf_findings](../../examples/bid-study/tests/test_labs.py)，比较 sample()、替换为 A、去掉签署信息和页面不可读这四种输入。然后运行 `python lab.py case agent`，查一次有效批准后断线的处理。

<details>
<summary>交卷后再对照三版结果</summary>

| 稿次 | 看到的证据 | 本项文件分 | 交接意见 |
| --- | --- | ---: | --- |
| 错附 | 表列 A、C，附件 B、C | 2 | 缺 A，另标出错附的 B |
| 缺页 | 附件 A、C，A 缺双方盖章页 | 2 | 沿用能核实的内容，仅追 A 缺页 |
| 补正 | A、C 关键页齐全 | 4 | 文件证据满足题设，继续核实授权 |

书仓测试按错附、补正、抽页的顺序得到 2、4、2。产品演练按错附、缺页、补正得到 2、2、4。按稿件状态比较，不能把数组下标当成稿次。在产品离线检查中，补正稿的文件支持分为 4，已核授权分为 0，表示当前拿不到授权依据。不可写成合同无效。

</details>

## 换工程复查

在[产品原版说明](https://github.com/utopian-yuan/ontology-bid/blob/97d8deb8865fab24ed0e5a7554e960bd0923b236/README.md)的“离线审标”下找 journey 与 inspect。先比较导出的三份 PDF 和内部记录有哪些不同，另核[逐页规则](https://github.com/utopian-yuan/ontology-bid/blob/97d8deb8865fab24ed0e5a7554e960bd0923b236/bid/review.py)。本书的测试不会启动产品，也不会接触产品目录。

**再换一个条件**　遮住 A 的一页。读取失败和确认缺签署页分别应该交给谁？在报告里留下未读页码，回到原件再决定能否生成补证任务。
