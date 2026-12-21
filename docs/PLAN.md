# 开发计划

分支 `my-switch`。先提交规格与计划，再实现 `student.py`，随后做实验、界面与报告。每个任务完成后回填"完成情况"并写明证据位置。

|任务|前置条件|实现文件|验收命令|完成情况|
|---|---|---|---|---|
| 1 跑通基准演示与初始测试|Python 3.12、Git、克隆课程仓库|—|`python demo.py --baseline`；`python run_public_tests.py`（初始 0/30）|已完成：2026-12-21 基准演示三种策略均为 87.5%；初始公开测试 0/30|
| 2 编写规格与计划|任务 1|docs/SPEC.md、docs/PLAN.md|阅读并逐条核对协议 PROTOCOL.md|已完成：SPEC 列出事件、状态、动作次序、边界条件与验收条件 A1–A6|
| 3 实现协议层与四种基准策略|任务 2|student.py|`python run_public_tests.py` → 30/30（A1）|待完成|
| 4 对照课堂参考数据|任务 3|—|`python demo.py --group 8 --size 600 --seed 42`，核对 A2|待完成|
| 5 实现并调优 custom 策略|任务 3|student.py、results/|`python results/run_experiments.py`，核对 A3、A4|待完成|
| 6 自拟测试|任务 3、5|student_tests/|`python student_tests/run_tests.py`（A5），保留两组先失败后通过的记录|待完成|
| 7 操作台|任务 3|frontend/|按 frontend/README.md 启动并操作（A6）|待完成|
| 8 对照实验与四张图|任务 5|results/|`python results/run_experiments.py`、`python results/plot_figures.py`，检查原始数据与图|待完成|
| 9 报告与过程记录|任务 4–8|report/REPORT.docx、docs/AI_LOG.md、docs/ACCEPTANCE.md|按 ACCEPTANCE 表逐项回读证据|待完成|
| 10 提交与 PR|任务 9|—|推送分支；向 `jwentong/final_project` 的 main 发起一个 PR，标题 `现代交换期末-范睿恒-2024271068`|待完成|
