# 验收记录

环境：Windows 11，Python 3.12.15，课程仓库 `jwentong/final_project` 的 fork `fruin6767/final_project`，分支 `my-switch`，PR：https://github.com/jwentong/final_project/pull/11 。所有命令在项目根目录执行。

## 验收条件逐项核对

|场景|预期|实际|命令及证据路径|提交编号|
|---|---|---|---|---|
|A1 公开用例|`通过 30/30`|本地 `通过 30/30，基础功能 50.00/50`；GitHub 机器人（Docker，python:3.12-slim）对提交 0346d522 的评论同为「通过 30/30，基础功能 50.00/50」|`python run_public_tests.py`；PR #11 的机器人评论|ac1084b|
|A2 基准模式与课堂参考值一致（H8，种子 42）|random 93.5% / 5.93；round_robin 90.67% / 5.94；least_load 93.5% / 5.49|random 0.935 / 5.932；round_robin 0.9067 / 5.945；least_load 0.935 / 5.487，全部一致|`python demo.py --group 8 --size 600 --seed 42`|ac1084b|
|A3 custom 在 8 类场景无协议错误|0 次非法调度 / 非法终态 / 未处理回执|8 类 × 10 个种子（42、1–9）全部 0 次协议错误|`python results/evaluate.py`；原始数据 `results/data/evaluate_10seeds.json`|ac1084b、56aab43|
|A4 custom 的 P 不低于三种基准策略|每类场景 custom 均值最高|10 个种子均值：H1 3.555、H2 3.550、H3 3.478、H4 2.314、H5 3.185、H6 3.556、H7 3.423、H8 3.397，合计 27.46；各类最佳基准合计 24.32|`results/data/evaluate_10seeds.txt`|56aab43|
|A5 边界行为（取消、重复请求、过期回执、前驱失败、到期与完成同刻等）|符合 SPEC 第 5 节|23 个自拟测试全部通过|`python student_tests/run_tests.py`|cc21c98|
|A6 操作台|能发起请求、切换节点上下线，显示拓扑、路径、负载、队列、结果，数据来自真实 Switch|API 与页面检查通过；演示脚本日志：`offline A => [['start','T1','B']]`，A 的旧回执被忽略，T1 只交付一次|`python frontend/console.py`，说明见 `frontend/README.md`|7ea635c|
|响应长度与耗时|单次响应 < 64 KiB、< 4 s|H2（2000 请求）单次响应最大 < 8 KiB（自拟测试）；单组仿真最长 0.24 s|`student_tests/run_tests.py`、`results/data/evaluate_10seeds.txt`|cc21c98|
|可复现性|同一输入两次运行结果一致|random 模式两次运行动作序列完全一致；H8 种子 42 三次运行均为 3.515 分|`student_tests/run_tests.py`、`results/evaluate.py --group 8 --seeds 42`|cc21c98|

## 先失败后通过的记录

`python student_tests/regress.py` 把 `student.py` 复制到临时目录并注入缺陷，再运行对应测试（2026-12-21 实际输出）：

~~~text
[预期失败] 初始骨架版本（课程仓库 7bb6e88）
    FAILED (failures=1)
[预期失败] 缺陷 A：done 事件不核对当前执行者（旧回执被当作有效回执）
    FAILED (failures=1)
[预期失败] 缺陷 B：利用率只统计已累积占用，看不到同一时刻刚派发的任务
    FAILED (failures=1)
[正式代码通过] 以上测试在当前 student.py 上
    OK
回归证据完整
~~~

1. 公开测试：初始骨架版本 `step()` 返回 `None`，`run_public_tests.py` 输出 `通过 0/30`；实现协议层后输出 `通过 30/30`。
2. 缺陷 A 对应自拟测试 `test_stale_receipt_after_reroute_is_ignored_and_delivery_is_single`：注入后 A 的旧回执被当作有效回执，测试失败；正式代码返回 `[]`，通过。
3. 缺陷 B 对应自拟测试 `test_custom_splits_simultaneous_tasks_over_identical_nodes`：注入后同一时刻的两个任务被压到同一个节点，测试失败；正式代码各占一个节点，通过。

## 剩余问题与说明

- H4（热点）与 H5（异构高负载）的按时完成率受节点容量限制：到达率约为服务能力的 2 倍以上，所有策略的 R 都在 0.33–0.50 之间，custom 的优势主要来自不派发必然超时的任务（成本更低）和 EDF 式的优先级。
- custom 的参数是在课程公开的场景生成器上用 10 个种子扫描得到的；隐藏评测使用私有种子，但生成规则相同，预期结论一致。
- 操作台页面在 1150 像素以下宽度切换为单列布局；未在高分屏上逐一核对截图。
- 报告中的图为脚本生成（`results/plot_figures.py`、`report/build_report.py`），数字均来自 `results/data/`。
