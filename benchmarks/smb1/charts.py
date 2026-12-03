"""Render the SMB1 figures from the verified attempts. Requires matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, PercentFormatter

from score import RESULTS, load_attempts, summarize

MEDIA = Path(__file__).resolve().parents[2] / "docs/media/smb1-v2"
BLUE = "#1A15AF"
GOLD = "#FFC71F"


def style_axis(ax):
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E5E6EF")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)


def save(fig, name):
    output = MEDIA / f"{name}.svg"
    fig.savefig(output, metadata={"Date": None})
    lines = output.read_text(encoding="utf-8").splitlines()
    output.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8")
    plt.close(fig)


def single_attempt_chart(ranked):
    fig, (passed, progress) = plt.subplots(1, 2, sharey=True, figsize=(9, 6.2),
                                           layout="constrained")
    y = range(len(ranked))
    fig.suptitle("SMB1 v2  ·  Single-attempt results", color=BLUE, fontweight="bold")
    bars = passed.barh(y, [r["passed"] for r in ranked], height=0.6, color=BLUE)
    passed.bar_label(bars, padding=3, fontsize=10)
    passed.set_yticks(y, [r["model"] for r in ranked])
    passed.invert_yaxis()
    passed.set_title("Tasks passed (out of 20)", fontsize=11)
    passed.set_xlim(0, 20)
    passed.xaxis.set_major_locator(MultipleLocator(5))

    values = [r["progress_pct"] for r in ranked]
    bars = progress.barh(y, values, height=0.6, color=GOLD)
    progress.bar_label(bars, labels=[f"{v:.1f}%" for v in values], padding=3, fontsize=10)
    progress.set_title("Mean progress", fontsize=11)
    progress.set_xlim(0, 100)
    progress.xaxis.set_major_locator(MultipleLocator(25))
    progress.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    for ax in (passed, progress):
        style_axis(ax)
    save(fig, "single-attempt")


def comparison_chart(models, values, name, title):
    fig, ax = plt.subplots(figsize=(9, 1.7 + 0.6 * len(models)), layout="constrained")
    series = [("bare1", "Single attempt", "#979AC6"),
              ("bare_bo3", "Bare best of 3", BLUE), ("harness", "Harness (up to 3)", GOLD)]
    width = 0.72 / len(series)
    for i, (arm, label, color) in enumerate(series):
        y = [j + width * (i - 1) for j in range(len(models))]
        bars = ax.barh(y, [values[m, arm] for m in models], height=width, label=label, color=color)
        ax.bar_label(bars, padding=4, fontsize=9)
    ax.set_yticks(range(len(models)), models)
    ax.invert_yaxis()
    ax.set_xlim(0, 20.5)
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.set_xlabel("Public tasks passed (out of 20)")
    style_axis(ax)
    ax.set_title(f"SMB1 v2  ·  {title}", loc="left", fontweight="bold", pad=14, color=BLUE)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
    save(fig, name)


def charts(rows):
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "smb1-v2",
                         "font.family": "DejaVu Sans", "font.size": 11})
    values = {(r["model"], r["arm"]): r["passed"] for r in rows}
    ranked = sorted((r for r in rows if r["arm"] == "bare1"),
                    key=lambda r: (-r["passed"], -r["progress_pct"], r["model"]))
    single_attempt_chart(ranked)
    paired = [r["model"] for r in ranked if (r["model"], "harness") in values]
    comparison_chart(paired, values, "top5", "Top five under the same retry budget")
    selected = [m for m in paired if values[m, "harness"] >= values[m, "bare_bo3"]]
    comparison_chart(selected, values, "harness-matches-or-beats-bare",
                     "Harness matches or beats bare best of 3")


if __name__ == "__main__":
    charts(summarize(load_attempts(RESULTS / "attempts.jsonl.gz")))
