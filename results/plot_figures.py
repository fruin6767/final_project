"""读取 results/data/*.csv，绘制任务书要求的四张对照图到 results/figures/。

运行（在项目根目录；绘图需要 matplotlib，交换机与实验脚本本身只依赖标准库）：
    python results/plot_figures.py
每张图都标明横轴、纵轴、单位与图例；数据来自 run_experiments.py 的原始记录。
"""
import csv
import os
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "figures")
LABEL = {"random": "随机 random", "round_robin": "轮询 round_robin",
         "least_load": "最小负载 least_load", "custom": "自主策略 custom"}
STYLE = {"random": ("o", "#6366f1"), "round_robin": ("s", "#f59e0b"),
         "least_load": ("^", "#3885bb"), "custom": ("D", "#006a53")}
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def load(name, key, values):
    """按 (mode, key) 聚合多个种子的均值；返回 {mode: ([x...], [mean(values)...])}。"""
    rows = list(csv.DictReader(open(os.path.join(DATA, name), encoding="utf-8")))
    buckets = defaultdict(list)
    for r in rows:
        buckets[(r["mode"], float(r[key]))].append([float(r[v]) if r[v] != "" else None for v in values])
    out = {}
    for (mode, x), items in buckets.items():
        cols = []
        for i in range(len(values)):
            col = [it[i] for it in items if it[i] is not None]
            cols.append(sum(col) / len(col) if col else None)
        out.setdefault(mode, []).append((x, cols))
    return {mode: sorted(points) for mode, points in out.items()}


def line_chart(name, key, values, xlabel, ylabel, title, fname, percent=True, extra=None,
               xmul=1.0, xticks=False, mean_x=None):
    data = load(name, key, values + ([mean_x] if mean_x else []))
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=160)
    ax2 = ax.twinx() if extra else None
    for mode in ("random", "round_robin", "least_load", "custom"):
        marker, color = STYLE[mode]
        xs = [(p[1][-1] if mean_x else p[0]) * xmul for p in data[mode]]
        ys = [p[1][0] * (100 if percent else 1) for p in data[mode]]
        ax.plot(xs, ys, marker=marker, color=color, label=LABEL[mode], linewidth=1.8, markersize=5)
        if extra:
            ax2.plot(xs, [p[1][1] * 100 for p in data[mode]], marker=marker, color=color,
                     linewidth=1, markersize=4, linestyle="--", alpha=0.7)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    if extra:
        ax2.set_ylabel(extra)
        ax2.set_ylim(0, 105)
        ax.set_ylim(0, max(p[1][0] for m in data for p in data[m]) * 1.25)
    else:
        ax.set_ylim(min(90, min(p[1][0] * 100 for m in data for p in data[m]) - 1), 101)
    if xticks:
        ax.set_xticks([p[0] * xmul for p in data["custom"]])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=4,
              fontsize=8, handlelength=1.6, columnspacing=1.2, frameon=False)
    fig.tight_layout()
    path = os.path.join(FIG, fname)
    fig.savefig(path)
    plt.close(fig)
    return path


def bar_chart():
    rows = list(csv.DictReader(open(os.path.join(DATA, "exp4.csv"), encoding="utf-8")))
    per_mode = defaultdict(list)
    for r in rows:
        if r["cost"]:
            per_mode[r["mode"]].append(float(r["cost"]))
    modes = ["random", "round_robin", "least_load", "custom"]
    means = [sum(per_mode[m]) / len(per_mode[m]) for m in modes]
    fig, ax = plt.subplots(figsize=(6, 4), dpi=160)
    bars = ax.bar([LABEL[m] for m in modes], means, color=[STYLE[m][1] for m in modes], width=0.6)
    for b, v in zip(bars, means):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f}", ha="center", fontsize=10)
    ax.axhline(4, color="#dc2626", linestyle="--", linewidth=1, label="参考值 4（min(1, 4/C) 达到上限）")
    ax.set_ylabel("单位成功任务成本（仿真单位 / 个）")
    ax.set_xlabel("路由策略")
    ax.set_title("四种策略的单位成功任务成本（H1–H8 共 40 组均值）")
    ax.set_ylim(0, max(means) + 1)
    ax.legend(fontsize=9)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    path = os.path.join(FIG, "fig4_cost_per_success.png")
    fig.savefig(path)
    plt.close(fig)
    return path, dict(zip(modes, means))


def main():
    os.makedirs(FIG, exist_ok=True)
    paths = []
    paths.append(line_chart("exp1.csv", "scale", ["rate"], "平均到达率（请求 / 秒）", "按时完成率（%）",
                            "到达率与按时完成率（H1 业务，200 请求，5 个种子均值）",
                            "fig1_arrival_rate_vs_on_time.png", mean_x="arrival_rate"))
    paths.append(line_chart("exp2.csv", "nodes", ["raw_latency", "rate"], "节点数量（个）",
                            "平均服务时延（秒）", "节点数量与平均服务时延（实线为时延，虚线为右轴成功率）",
                            "fig2_nodes_vs_latency.png", percent=False, extra="按时完成率（%）", xticks=True))
    paths.append(line_chart("exp3.csv", "ratio", ["rate"], "故障节点比例（%）", "完成率（%）",
                            "故障节点比例与完成率（第 30 秒下线并保持离线）",
                            "fig3_failure_ratio_vs_completion.png", xmul=100, xticks=True))
    p4, means = bar_chart()
    paths.append(p4)
    for p in paths:
        print("已生成", p)
    print("单位成功成本均值：", {LABEL[k]: round(v, 3) for k, v in means.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
