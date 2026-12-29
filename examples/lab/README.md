# AI 应用工程实验室

[逐章任务](../实验路线.md) · [单人工作台](../bid-study/README.md) · [阶段手册](../bid-study/STAGES.md) · [独立实验](../bid-study/LABS.md) · [项目对读](../../project/README.md)

先领题再看参考。以下从仓库根目录或离线包根目录运行。使用 Python 3.13。列任务、取起点、取参考、看产品对照只需标准库。执行测试先按工作台说明安装锁定的 Python 和 Web 依赖，激活虚拟环境。Windows 用户若无法创建目录链接，可以直接在取出的参考工程按阶段手册安装运行。

## 第一次用第 7 章练一次小改动

```sh
python lab.py list
python lab.py guide 7
python lab.py start 7 ../start-07
```

到 ../start-07，在页面增加一个采购包选择器。让有材料、选中空包、没有选择三种状态呈现不同提示。先写测试让错误出现，再改页面。保留第一次失败的输入，写一句给下一位维护者的交接说明。

```sh
python lab.py solution 7 ../reference-07
python lab.py verify 7
python lab.py project 7
```

verify 复跑书中完成态。你的改动要在自己的目录按[阶段工程手册](../bid-study/STAGES.md)单独执行测试，并用同一条件比较两份结果。脚本拒绝覆盖已有目录。

## 选择实验的范围

| 命令 | 覆盖范围 | 还要自己做什么 |
| --- | --- | --- |
| list、guide、project | 0 表示序章，1～39 按第一版编号 | 记录初答与交付物，project 只显示公开对照入口 |
| start、solution | 6～13 章，起点取前一章，6 从空结构开始 | 第 10 章补库，第 11～13 章各增加独立脚本 |
| verify 6～9 | 对应完成态的后端、前端测试和构建 | 自己的实现、浏览器操作另验 |
| verify 10～14 | 10 装配与语法，11～13 离线脚本，14 配置 | [PostgreSQL 实操](../bid-study/STAGES.md)、[试装](../bid-study/DELIVERY.md)和故障恢复另验 |
| verify 0～5、15～37 | 运行相关场景的合成断言，31 运行整合测试集 | 流程、架构、协作、实际运行条件依本章验收 |
| verify 38、39 | 两道毕业题的最小规则断言 | 交付完整功能、旧版升级、换样与回退 |

## 按业务场景复算

```sh
python lab.py case notice
python lab.py case contract-review
python lab.py case knowledge
python lab.py case qualification
python lab.py case document
python lab.py case agent
python lab.py case pricing
python lab.py case delivery
```

前三项检查公告、PDF 与授权。人员算例按已核实的人员号取高，文档算例在内存读写 Office 文件。后三项演练审批后重开、核账与回退规则。一个基础测试可能被多个场景复用。验收记录请写清命令与覆盖范围。

[空白交接单](../../docs/guide/handover.md) · [断线回执的额外检查](../../docs/planning/edition-2/production/README.md#run)
