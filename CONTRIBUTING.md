# 参与《AI 应用工程：从需求到交付》

提交勘误时请写明章号、节号、代码提交、依赖版本、材料轮次、请求或练习编号、预期结果与实际现象。只提交可公开的合成数据。请勿附上真实项目材料、后台凭据或带账号的日志。

## 修改一章

沿用[本书约定](docs/chapters/bid/WRITING.md)、[案例编号](docs/guide/cases.md)和[章节模板](docs/templates/chapter.md)。让读者完成一次能失败的操作，把同一处修改带回[验收卡](docs/guide/acceptance.md)。保持章号和上下章链接稳定。第 6～14 章的 `<!-- lab ... -->` 指向可装配的代码块，移动时与围栏一起移动。更新依赖时同步检查安装命令、锁文件和容器构建。

从[配套工程](examples/bid-study/README.md)安装依赖，在根目录运行下列检查。涉及浏览器、数据库和容器时另走相应的实机流程。

```sh
python3.13 -B scripts/check_book.py
examples/bid-study/.venv/bin/python -B scripts/check_stages.py
(cd examples/bid-study && .venv/bin/python -m pytest -q tests)
npm --prefix examples/bid-study/web test
npm --prefix examples/bid-study/web run build
node --test examples/meeting-actions/review.test.js
```

提交说明中分列做过的检查和仍未验证的条件。已有的 `ch01`、`ch02` 属于[会议助手](docs/legacy.md)，保持原样。当前阶段源码由同一提交中的正文和装配脚本生成。
