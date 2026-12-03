"""Render the SMB1 figures from the verified attempts. Requires matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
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


def single_attempt_chart(ranked, lang):
    zh = lang == "zh"
    fig, (passed, progress) = plt.subplots(1, 2, sharey=True, figsize=(9, 6.2),
                                           layout="constrained")
    y = range(len(ranked))
    fig.suptitle("SMB1 v2  ·  单次裸跑成绩" if zh else "SMB1 v2  ·  Single-attempt results", color=BLUE, fontweight="bold")
    bars = passed.barh(y, [r["passed"] for r in ranked], height=0.6, color=BLUE)
    passed.bar_label(bars, padding=3, fontsize=10)
    passed.set_yticks(y, [r["model"] for r in ranked])
    passed.invert_yaxis()
    passed.set_title("通过题数（共 20 题）" if zh else "Tasks passed (out of 20)", fontsize=11)
    passed.set_xlim(0, 20)
    passed.xaxis.set_major_locator(MultipleLocator(5))

    values = [r["progress_pct"] for r in ranked]
    bars = progress.barh(y, values, height=0.6, color=GOLD)
    progress.bar_label(bars, labels=[f"{v:.1f}%" for v in values], padding=3, fontsize=10)
    progress.set_title("平均过程分" if zh else "Mean progress", fontsize=11)
    progress.set_xlim(0, 100)
    progress.xaxis.set_major_locator(MultipleLocator(25))
    progress.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    for ax in (passed, progress):
        style_axis(ax)
    save(fig, f"single-attempt-{lang}")


def comparison_chart(models, values, lang):
    zh = lang == "zh"
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    fig.suptitle("SMB1 v2  ·  前五名同预算对照" if zh else "SMB1 v2  ·  Same-budget comparison",
                 color=BLUE, fontweight="bold")
    series = [("bare1", "单次裸跑" if zh else "Single attempt", "#979AC6"),
              ("bare_bo3", "裸跑 Best-of-3" if zh else "Bare best of 3", BLUE),
              ("harness", "Harness（最多 3 次）" if zh else "Harness (up to 3)", GOLD)]
    width = 0.72 / len(series)
    for i, (arm, label, color) in enumerate(series):
        y = [j + width * (i - 1) for j in range(len(models))]
        bars = ax.barh(y, [values[m, arm] for m in models], height=width, label=label, color=color)
        ax.bar_label(bars, padding=4, fontsize=9)
    ax.set_yticks(range(len(models)), models)
    ax.invert_yaxis()
    ax.set_xlim(0, 20.5)
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.set_xlabel("通过题数（共 20 题）" if zh else "Public tasks passed (out of 20)")
    style_axis(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
    save(fig, f"top5-{lang}")


def charts(rows):
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "smb1-v2",
                         "font.family": "DejaVu Sans", "font.size": 11})
    values = {(r["model"], r["arm"]): r["passed"] for r in rows}
    ranked = sorted((r for r in rows if r["arm"] == "bare1"),
                    key=lambda r: (-r["passed"], -r["progress_pct"], r["model"]))
    paired = [r["model"] for r in ranked if (r["model"], "harness") in values]
    paired.sort(key=lambda model: values[model, "bare_bo3"] - values[model, "harness"])
    for lang in ("en", "zh"):
        # Keep SVG text selectable and allow the viewer to fall back to a local CJK font.
        families = ["DejaVu Sans"]
        if lang == "zh":
            available = {font.name for font in fontManager.ttflist}
            candidates = ("Noto Sans CJK SC", "Microsoft YaHei", "Heiti SC", "Arial Unicode MS")
            families.extend(font for font in candidates if font in available)
        with plt.rc_context({"font.family": families + ["sans-serif"]}):
            single_attempt_chart(ranked, lang)
            comparison_chart(paired, values, lang)


if __name__ == "__main__":
    charts(summarize(load_attempts(RESULTS / "attempts.jsonl.gz")))
