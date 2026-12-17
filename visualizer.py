"""Console report and optional PNG chart."""
import textwrap

import config


def format_result(result):
    snippet = textwrap.shorten(result.text, width=60, placeholder="...")
    return (f"{result.label:<8} polarity {result.polarity:+.2f}  "
            f"confidence {result.confidence:.2f}  | {snippet}")


def format_report(results, summary, engine):
    lines = [f"\n=== Sentiment report ({engine} engine) ==="]
    lines += [format_result(r) for r in results]
    lines.append(f"\nTotal: {summary['total']}   "
                 f"Average polarity: {summary['average']:+.2f}")
    for label in config.LABELS:
        pct = summary["percentages"][label]
        lines.append(f"{label:<8} {summary['counts'][label]:>4}  {pct:5.1f}%  "
                     f"{'#' * round(pct / 4)}")
    for title, key in (("Top positive", "top_positive"), ("Top negative", "top_negative")):
        lines.append(f"\n{title}:")
        lines += [f"  {format_result(r)}" for r in summary[key]] or ["  (none)"]
    return "\n".join(lines)


def save_chart(summary, path="sentiment_chart.png"):
    """Return a status message; never raise."""
    try:
        import matplotlib
        matplotlib.use("Agg")  # works without a display
        import matplotlib.pyplot as plt

        figure, axis = plt.subplots(figsize=(6, 4))
        bars = axis.bar(config.LABELS, [summary["counts"][k] for k in config.LABELS],
                        color=["#2e8b57", "#999999", "#c0392b"])
        axis.bar_label(bars)
        axis.set_title("Review sentiment")
        axis.set_ylabel("Reviews")
        figure.tight_layout()
        figure.savefig(path, dpi=120)
        plt.close(figure)
        return f"Chart saved to {path}"
    except ImportError:
        return "Chart skipped: matplotlib not installed (text report above is complete)."
    except Exception as error:
        return f"Chart skipped: {error}"
