"""One shared chart style for every figure, plus a save helper."""
from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib as mpl
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

COLOURS = {"PhonePe": "#2a78d6", "Google Pay": "#eb6834", "Paytm": "#1baf7a"}
TEXT_COLOURS = {"PhonePe": "#1d5fae", "Google Pay": "#b84a17", "Paytm": "#0f7a52"}  # darker, readable on white
GREY = "#a6a6a6"
DARK_GREY = "#5f5f5f"
INK = "#1f1f1f"
MUTED = "#6b6b6b"
GRID = "#e9e9e9"
BAND_COLOURS = {"25-27%": "#fbf4e2", "27.1-30%": "#fae8d4", "above 30%": "#fcecea"}
SOURCE = "Source: NPCI UPI ecosystem statistics, monthly app-wise data."
ENTRANT_CHART_START = "2023-01"  # entrants chart starts here; earlier months are in the table
FIG_DIR = Path(__file__).resolve().parents[1] / "figures"
DPI = 200
FIGSIZE = (9.0, 5.4)


def set_style() -> None:
    """Apply the shared chart style to matplotlib."""
    mpl.rcParams.update({
        "figure.figsize": FIGSIZE,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#c9c9c9",
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "axes.axisbelow": True,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "ytick.major.size": 0,
        "lines.linewidth": 2.0,
        "lines.solid_capstyle": "round",
        "legend.frameon": False,
        "svg.hashsalt": "upi-cap-analysis",
    })


def colour(app: str) -> str:
    """Brand colour for PhonePe, Google Pay and Paytm; grey for every other app."""
    return COLOURS.get(app, GREY)


def text_colour(app: str) -> str:
    """Readable text colour for an app's direct label."""
    return TEXT_COLOURS.get(app, DARK_GREY)


def new_figure(nrows: int = 1, ncols: int = 1, figsize: tuple[float, float] = FIGSIZE, sharey: bool = False,
               right: float = 0.84, top: float = 0.80, bottom: float = 0.10):
    """Figure with the shared margins: room on top for titles and on the right for labels."""
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, sharey=sharey, squeeze=False)
    fig.subplots_adjust(left=0.08, right=right, top=top, bottom=bottom, hspace=0.45, wspace=0.12)
    return fig, (axes[0, 0] if nrows * ncols == 1 else axes)


def add_titles(fig: plt.Figure, title: str, note: str, source: str = SOURCE) -> None:
    """Takeaway title in bold, with a small grey note and the source underneath."""
    wrapped = textwrap.fill(title, 66)
    fig.text(0.02, 0.965, wrapped, ha="left", va="top", fontsize=13.5, fontweight="bold", color=INK)
    lines = wrapped.count("\n") + 1
    fig.text(0.02, 0.965 - 0.058 * lines, f"{note}\n{source}", ha="left", va="top", fontsize=9, color=MUTED, linespacing=1.4)
    fig.subplots_adjust(top=fig.subplotpars.top - 0.058 * (lines - 1))


def percent_axis(ax: plt.Axes, decimals: int = 0) -> None:
    """Show y values (already in %) with a % sign."""
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=100, decimals=decimals))


def year_axis(ax: plt.Axes) -> None:
    """One tick per year on a monthly date axis."""
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def cap_line(ax: plt.Axes, level: float = 30.0, label: str = "30% cap") -> None:
    """Dashed horizontal line for the cap, labelled at the left edge."""
    ax.axhline(level, color=INK, linewidth=1.1, linestyle=(0, (5, 3)), zorder=1.5)
    ax.annotate(label, xy=(0, level), xycoords=("axes fraction", "data"), xytext=(3, 4),
                textcoords="offset points", fontsize=9, color=INK)


def reference_line(ax: plt.Axes, level: float, label: str) -> None:
    """Thin solid reference line with a small label at the left edge."""
    ax.axhline(level, color=MUTED, linewidth=0.9, zorder=1.5)
    ax.annotate(label, xy=(0, level), xycoords=("axes fraction", "data"), xytext=(3, 4),
                textcoords="offset points", fontsize=8.5, color=MUTED)


def mark_event(ax: plt.Axes, date: str | pd.Timestamp, label: str, y: float = 0.97) -> None:
    """Thin vertical line at an event date with a short label near the top."""
    x = pd.Timestamp(date)
    ax.axvline(x, color="#bdbdbd", linewidth=0.9, zorder=1)
    ax.annotate(label, xy=(x, y), xycoords=("data", "axes fraction"), xytext=(4, 0),
                textcoords="offset points", fontsize=8.5, color=MUTED, va="top")


def label_ends(ax: plt.Axes, x, labels: list[tuple[str, float, str]], min_gap: float) -> None:
    """Direct labels just right of the line ends, nudged apart so they never overlap."""
    ordered = sorted(labels, key=lambda item: item[1])
    placed: list[float] = []
    for _, y, _ in ordered:
        placed.append(max(y, placed[-1] + min_gap) if placed else y)
    for (text, _, colour_), y in zip(ordered, placed):
        ax.annotate(text, xy=(x, y), xytext=(8, 0), textcoords="offset points", va="center",
                    fontsize=9.5, fontweight="bold", color=colour_, annotation_clip=False)


def save_fig(fig: plt.Figure, name: str, folder: Path = FIG_DIR) -> list[Path]:
    """Save a figure as PNG (200 dpi) and SVG in figures/ and return both paths."""
    folder.mkdir(parents=True, exist_ok=True)
    png, svg = folder / f"{name}.png", folder / f"{name}.svg"
    fig.savefig(png, dpi=DPI, metadata={"Software": None})
    fig.savefig(svg, metadata={"Date": None})
    return [png, svg]
