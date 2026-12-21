# 会议行动项助手

[课程目录](../../docs/README.md) · [第 1 章　需求分析](../../docs/chapters/01-requirements.md) · [第 2 章　产品设计](../../docs/chapters/02-product-design.md)

用两条固定建议演练从会议原文到人工确认的过程。示例没有调用模型、上传数据、分派真实任务或连接外部服务。

## 运行页面

下载或克隆整个仓库后，直接用浏览器打开本目录的 `index.html`。页面只用本地文件，不需要启动服务器。

1. 参照原文，把第一条标题补全为“周四下班前将试用名单发给客服组”，点击“确认加入待办”。
2. 第二条还没有定论。点击“忽略此条”，最终清单应该只有陈禾的一条待办。
3. 点击“重新演练”或刷新页面，恢复到两条固定建议。

## 阅读源码

| 文件 | 阅读重点 |
| --- | --- |
| [review.js](review.js) | 样例数据、复核规则和待办清单 |
| [review.test.js](review.test.js) | 六组业务验收用例 |
| [index.html](index.html) | 原话、表单、进度与清单 |
| [page.js](page.js) | 表单提交、错误提示和成功后刷新 |
| [style.css](style.css) | 桌面端并排对照，手机端按阅读顺序纵向展示 |

在仓库根目录运行 `node --test examples/meeting-actions/review.test.js`。如果已经切换到当前示例目录，运行 `node --test review.test.js` 即可。建议使用 Node.js 22 或更高版本。
