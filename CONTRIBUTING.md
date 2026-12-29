# 参与《AI 应用工程：从需求到交付》

提交勘误时请写明章号、节号、代码提交、依赖版本、材料轮次、请求或练习编号、预期结果与实际现象。只提交可公开的合成数据。请勿附上真实项目材料、后台凭据或带账号的日志。

## 修改一章

沿用[本书约定](WRITING.md)、[案例编号](docs/guide/cases.md)和[章节模板](docs/templates/chapter.md)。让读者完成一次能失败的操作，把同一处修改带回[验收卡](docs/guide/acceptance.md)。保持章号和上下章链接稳定。第 6～14 章的 `<!-- lab ... -->` 指向可装配的代码块，移动时与围栏一起移动。更新依赖时同步检查安装命令、锁文件和容器构建。

从[配套工程](examples/bid-study/README.md)安装依赖，在根目录运行下列检查。涉及浏览器、数据库和容器时另走相应的实机流程。

```sh
python3.13 -B scripts/check_book.py
examples/bid-study/.venv/bin/python -B scripts/check_stages.py
examples/bid-study/.venv/bin/python -B examples/verify_all.py
(cd examples/bid-study && .venv/bin/python -m pytest -q tests)
npm --prefix examples/bid-study/web test
npm --prefix examples/bid-study/web run build
node --test examples/meeting-actions/review.test.js
```

提交说明中分列做过的检查和仍未验证的条件。已有的 `ch01`、`ch02` 属于[会议助手](docs/legacy.md)，保持原样。当前阶段源码由同一提交中的正文和装配脚本生成。

## 出版与复核

在 Python 3.13 环境中安装 scripts/requirements-publish.txt。额外安装的出版依赖可用独立虚拟环境管理。准备 Playwright 的 Chromium，或设置 CHROMIUM_BIN 指向本机 Chromium。桌面排印使用苹方、宋体，Linux 使用 Noto CJK 与等宽字体。不同平台重排会改变分页。

```sh
python -m pip install -r scripts/requirements-publish.txt
python -m playwright install chromium
python scripts/sync_catalog.py --check
python scripts/check_book.py
python scripts/build_pdf.py
python scripts/build_materials.py
python scripts/build_site.py
python scripts/check_publication.py
python scripts/check_reader.py
```

核对已提交的 PDF 与链接时可跳过 build_pdf.py。若不运行 check_reader.py，也无需安装 Chromium。清单更新后去掉 sync_catalog.py 的 --check 重新生成。重绘流程图时在仓库外的临时目录安装 mermaid@11.12.2，调用 `python scripts/render_diagrams.py /path/to/mermaid/dist/mermaid.min.js`。图稿与原始围栏一起复核，再重做发布件。

离线包只从 Git 索引中选取已列入的材料并取工作区内容。请先审查文件范围，在干净副本重做最终构建。site 是构建输出，站点只发布生成目录。利用 `python -m http.server 8090 --bind 127.0.0.1 --directory site` 在本机检查目录、搜索、章节跳转与下载。站点构建不访问模型或相邻工程。

书稿质量由 [写作规范](WRITING.md) 和[六套工作规范](docs/planning/edition-2/production/README.md)约束。外部项目提交记录只作为阅读来源，不把文档对读说成实际产品运行。
有意修改教学代码或图源时，先审查差异，复跑章节实验，随后用 `python scripts/check_book.py --update-blocks` 更新 [围栏清单](examples/stages/blocks.json)。普通验证只读清单，避免整理链接时误改可运行代码。
