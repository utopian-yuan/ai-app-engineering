# 学校采购公告复核工作台

[返回全书](../../docs/chapters/bid/README.md) · [验收卡](../../docs/guide/acceptance.md) · [阶段开发](STAGES.md) · [后续实验](LABS.md) · [容器交付](DELIVERY.md) · [可选模型对照](ONLINE.md)

本目录是第 13～14 章的整合版，面向**一个人、本机、固定四页虚构公告**。每次新建练习都从原公告和一条已确认的站内提醒开始，保存后可以刷新、重启和回查。它不提供多人登录，知道项目地址的本机使用者都能操作。不要公开端口或放入真实投标内容。

## 第一次启动

以下命令从本目录执行，适用于 macOS、Linux 的 Bash 或 Zsh。先准备 Python 3.13、Node.js 24 与 npm。第一次安装需要联网下载依赖，运行固定回放不依赖联网。

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m alembic upgrade head
npm --prefix web ci
npm --prefix web run build
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Windows PowerShell 可用 `py -3.13 -m venv .venv` 和 `.\.venv\Scripts\Activate.ps1` 代替前两行。若当前环境不允许激活脚本，直接把后续各行的 `python` 换成 `.\.venv\Scripts\python.exe`。

访问 [本机工作台](http://127.0.0.1:8000/)。服务端通过 [就绪检查](http://127.0.0.1:8000/api/ready) 报告迁移、初始项目和回放是否可用。开发时另开终端运行 `npm --prefix web run dev`，在 [开发入口](http://127.0.0.1:5173/) 操作，API 仍在 8000。

## 五笔决定，三次核对

1. 新建练习，收藏带 `?project=school-…` 的地址。M0 中可见 A1 和 A2，D0 已按 A1 启用 6 月 12 日 17 时的提醒。
2. 接收更正 B1。点“分析截止时间”。故意给出的 19 日被标为依据不足。人工核对 B1，写明“已改期，B2 未到”，确认暂停。刷新并确认没有回填 12 日。
3. 补 B2。先不确认，提醒仍为暂停。试填 6 月 19 日 17 时并写依据，确认应被拒。改为 **2026 年 6 月 18 日 17 时，北京时间**，核对后启用。
4. 选择演示方式，确认改交视频，记录须复查正文与附件。选择首页，确认沿用 A2。两项也可在缺 B2 时先办。
5. 打开操作历史。R2 共三笔，R1 和 R3 各一笔。重新启动后访问同一地址，查先前暂停的原句。新建练习会保留旧数据，访问根地址则回到内置的 `school`。

说明仅保存站内提醒状态，不发日历、短信或任何外部通知。分析器使用固定合成输出。单人决定的业务时间与本机实际操作时间分开记录。

## 验证修改

```sh
python -m pytest -q tests
npm --prefix web test
npm --prefix web run build
```

要从页面实测，保持服务运行，在另一个终端进入相同目录并激活虚拟环境。浏览器测试是可选开发依赖，首次需要下载 Chromium。

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py http://127.0.0.1:8000
```

它会新建合成项目，模拟已写入而回包丢失，刷新后找回回执，测试 390 像素宽度、错期拒绝和操作历史。设置 `CHROMIUM_BIN` 可指定本机可用的 Chromium。需要截图可另加 `--images .local/screens`。每次运行都保留该项目供复查。

## 按故障位置查

| 现象 | 先查什么 |
| --- | --- |
| 首页 404，健康检查正常 | 确认构建成功且 `web/dist/index.html` 存在，随后重启 API。静态目录在进程启动时挂载 |
| 就绪返回 503 | 从本目录运行 `python -m alembic current`，应为 `001_school`。安装与启动要使用同一环境和数据库 |
| 找不到刚才的决定 | 确认项目号、当前目录及 `STORE`。默认文件是本目录的 `study.sqlite3` |
| 提示待核编号 | 在原标签页先查原回执。若没有记录，检查服务后用相同参数原样重试 |
| 时间被拒绝 | 先核实 M2 与 B2，输入含年份的本地时间，页面按北京时间发送 |
| 提示版本已过期 | 重新读取并对照其他窗口已经完成的决定，再决定是否需要提交 |

[前端样式与交互约定](DESIGN.md) · [接口与数据库差异](STAGES.md) · [实测与限制](../../docs/guide/verification.md)
