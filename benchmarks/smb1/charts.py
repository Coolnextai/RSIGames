"""Render both SMB1 figures from the verified attempts. Requires matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from score import RESULTS, load_attempts, summarize

MEDIA = Path(__file__).resolve().parents[2] / "docs/media/smb1-v2"
BLUE = "#1A15AF"
GOLD = "#FFC71F"


def charts(rows):
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "smb1-v2",
                         "font.family": "DejaVu Sans", "font.size": 11})
    values = {(r["model"], r["arm"]): r["passed"] for r in rows}
    ranked = sorted((r for r in rows if r["arm"] == "bare1"),
                    key=lambda r: (-r["passed"], -r["progress_pct"], r["model"]))
    for paired in (False, True):
        models = [r["model"] for r in ranked if not paired or (r["model"], "harness") in values]
        fig, ax = plt.subplots(figsize=(9, 4.7 if paired else 6.2), layout="constrained")
        series = [("bare1", "Single attempt", BLUE)]
        if paired:
            series = [("bare1", "Single attempt", "#979AC6"),
                      ("bare_bo3", "Bare best of 3", BLUE), ("harness", "Harness (up to 3)", GOLD)]
        width = 0.72 / len(series)
        for i, (arm, label, color) in enumerate(series):
            y = [j + width * (i - (len(series) - 1) / 2) for j in range(len(models))]
            bars = ax.barh(y, [values[m, arm] for m in models], height=width, label=label, color=color)
            ax.bar_label(bars, padding=4, fontsize=9)
        ax.set_yticks(range(len(models)), models)
        ax.invert_yaxis()
        ax.set_xlim(0, 20.5)
        ax.xaxis.set_major_locator(MultipleLocator(5))
        ax.set_xlabel("Public tasks passed (out of 20)")
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#E5E6EF")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        title = "Top five under the same retry budget" if paired else "Single-attempt results"
        ax.set_title(f"SMB1 v2  ·  {title}", loc="left", fontweight="bold", pad=14, color=BLUE)
        if paired:
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
        name = "top5" if paired else "single-attempt"
        output = MEDIA / f"{name}.svg"
        fig.savefig(output, metadata={"Date": None})
        lines = output.read_text(encoding="utf-8").splitlines()
        output.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8")
        plt.close(fig)


if __name__ == "__main__":
    charts(summarize(load_attempts(RESULTS / "attempts.jsonl.gz")))
