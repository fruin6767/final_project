# 结果

可复现脚本、原始数据与四张性能图。交换机与实验脚本只依赖标准库；绘图脚本另需 matplotlib。

## 复现命令（在项目根目录，Python 3.12）

~~~bash
python run_public_tests.py                               # 公开用例 30/30
python demo.py --group 8 --size 600 --seed 42            # 四种策略在 H8 上的指标
python results/evaluate.py                               # 8 类场景 × 10 个种子，五种策略的 P 与得分
python results/run_experiments.py                        # 四个对照实验，写入 results/data/exp1–4.csv
python results/plot_figures.py                           # 读取 CSV 绘制 results/figures/ 下的四张图
~~~

## 文件

| 文件 | 内容 |
|---|---|
| `evaluate.py` | 进程内评测：把事件直接送给 `student.Switch`，调用原版 `simulator.simulate`，按 SCORING.md 计算 P 与得分 |
| `run_experiments.py` | 四个对照实验，固定业务输入与随机种子，四种策略各跑一遍 |
| `plot_figures.py` | 读取原始数据绘制四张图 |
| `data/params.json` | 种子 (42–46)、策略、到达率缩放、节点数、故障数等参数 |
| `data/exp1.csv` | 到达率 – 按时完成率（H1 业务 200 请求，到达时间缩放 0.5–16 倍，允许时长不变） |
| `data/exp2.csv` | 节点数 – 平均服务时延（2–20 个节点，业务固定；含未归一化时延与成功率） |
| `data/exp3.csv` | 故障节点比例 – 完成率（第 30 秒让 0–8 个节点下线并保持离线） |
| `data/exp4.csv` | 8 类默认场景 × 5 个种子下四种策略的 R、L、C、J、P、得分、总费用等 |
| `figures/fig1_arrival_rate_vs_on_time.png` | 图 1 |
| `figures/fig2_nodes_vs_latency.png` | 图 2 |
| `figures/fig3_failure_ratio_vs_completion.png` | 图 3 |
| `figures/fig4_cost_per_success.png` | 图 4 |

## 关键数据（5 个种子均值）

图 1（到达率 → 按时完成率）：到达率 2.54 请求/秒时 random 97.8%、round_robin 97.7%、least_load 97.5%、custom 99.6%；
5.07 请求/秒时分别为 92.2%、91.9%、92.1%、97.0%。三种基准策略在 2.5 请求/秒附近开始积压，custom 晚一个台阶。

图 2（节点数 → 平均服务时延）：2 个节点时成功率仅 40.1%，成功任务平均时延 2.6 秒（只有快任务来得及）；
6 个节点时成功率 99%，custom 时延 5.5 秒、least_load 5.4 秒；20 个节点时成功率 100%，custom 6.2 秒、least_load 4.8 秒。

图 3（故障比例 → 完成率）：第 30 秒下线 20%、40% 的节点，改派后完成率仍为 99.5%、99.3%（custom）；
下线 60% 时降至 80.1%，80% 时 43.1%——此时部分能力组已无在线节点，只能拒绝或到期。

图 4（策略 → 单位成功成本）：random 5.66、round_robin 5.63、least_load 5.59、custom 4.98（仿真单位 / 个）。
