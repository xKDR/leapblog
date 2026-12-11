"""The Leap Journal house chart style.

The rules come from the written dataviz guide (_design/dataviz-style-guide):

  colour     sky / peach lead; yellow is never a data series
  lines      3px, no markers along the line
  gridlines  horizontal only, 1px #E8E6DF; the zero baseline is 1.5px ink;
             no vertical grid, no box
  axis type  Public Sans SemiBold 12px, ink

The guide wins wherever it and the Figma article chart disagree. Figma only
supplies what the guide is silent on: the card around the chart (see
`.leap-figure` in theme/leap.scss).

Usage, from any post (posts/YYYY/MM/slug/index.qmd):

    import sys; sys.path.insert(0, "../../../../theme/charts")
    import leaptheme
    leaptheme.use()          # styles BOTH plotly and matplotlib

The page-level wrapper (title band, white panel, notes strip) is HTML —
see the `leap-figure` pattern in posts/_template.qmd.
"""
from pathlib import Path

# ---- tokens --------------------------------------------------------------
WHITE, BLACK = "#FFFEFA", "#161615"
GREY, BEIGE = "#8E8E88", "#F0EDE0"
YELLOW, SAPPHIRE, MUD, FOREST = "#FFCE00", "#002668", "#87270E", "#003F24"
SKY, PEACH, JADE = "#00B7E2", "#FF5F57", "#13A555"

#: Fixed categorical order — never cycled, never re-ranked per chart.
#: Per the dataviz style guide: YELLOW IS NEVER A DATA SERIES (it belongs
#: to the brand and fails on a light canvas). Sky+peach lead — they are also
#: the diverging pair (positive/negative). Order is machine-validated for
#: colour-vision separation (worst adjacent dE 18.0, protan).
SERIES = [SKY, PEACH, FOREST, JADE, SAPPHIRE, MUD]
#: Where a chart belongs to a research vertical, use its family:
VERTICALS = {"law": (PEACH, MUD), "economics": (JADE, FOREST),
             "policy": (SKY, SAPPHIRE)}
#: Diverging values (in/out, up/down): positive sky, negative peach (guide).
DIVERGING = (SKY, PEACH)
#: Sequential (magnitude) scale: one blue family, light to dark.
SEQUENTIAL = [(0.0, WHITE), (0.33, "#C4F7FF"), (0.66, SKY), (1.0, SAPPHIRE)]
GRID = "#E8E6DF"          # guide: pale rule colour, horizontal only
GRID_WIDTH = 1            # guide: 1px gridlines ...
BASELINE_WIDTH = 1.5      # ... and a 1.5px ink zero line
LINE_WIDTH = 3            # guide: 3px series line, no markers
TICK_SIZE = 12            # guide: 12px axis labels, Public Sans SemiBold
TICK_WEIGHT = 600

_FONTS_DIR = Path(__file__).resolve().parent.parent.parent / "assets" / "fonts"
FONT_UI = "Public Sans, Helvetica Neue, Arial, sans-serif"
#: CSS px -> matplotlib points, so a figure shown at its natural size
#: (figsize inches x 96px) carries the guide's pixel sizes.
_PT = 0.75


def use_plotly():
    """Register and set the 'leap' plotly template as default."""
    import plotly.graph_objects as go
    import plotly.io as pio

    tick = dict(family=FONT_UI, size=TICK_SIZE, color=BLACK,
                weight=TICK_WEIGHT)
    spike = dict(showspikes=True, spikemode="across", spikedash="dot",
                 spikethickness=1, spikecolor=GREY)
    pio.templates["leap"] = go.layout.Template(
        data=dict(
            scatter=[go.Scatter(line=dict(width=LINE_WIDTH))],
            scattergl=[go.Scattergl(line=dict(width=LINE_WIDTH))],
        ),
        layout=dict(
            font=dict(family=FONT_UI, size=TICK_SIZE, color=BLACK),
            paper_bgcolor=WHITE,
            plot_bgcolor=WHITE,
            colorway=SERIES,
            xaxis=dict(showgrid=False, linecolor=BLACK,
                       linewidth=BASELINE_WIDTH,
                       ticks="outside", tickcolor=GREY, ticklen=4,
                       tickfont=tick, title=dict(font=tick, standoff=12),
                       **spike),
            yaxis=dict(showgrid=True, gridcolor=GRID, gridwidth=GRID_WIDTH,
                       zeroline=True, zerolinecolor=BLACK,
                       zerolinewidth=BASELINE_WIDTH,
                       showline=False, ticks="",
                       tickfont=tick, title=dict(font=tick, standoff=12),
                       **spike),
            hovermode="x unified",
            hoverlabel=dict(font=dict(family=FONT_UI, size=13)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02,
                        xanchor="left", x=0, font=tick),
            margin=dict(t=30, r=20, b=50, l=60),
        )
    )
    pio.templates.default = "leap"


def use_matplotlib():
    """Register the vendored fonts and apply the house rcParams."""
    import logging
    import matplotlib
    from matplotlib import font_manager

    # Public Sans ships as a variable font; matplotlib resolves it but logs a
    # weight-lookup warning that would otherwise leak into rendered pages
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

    for ttf in _FONTS_DIR.glob("*.ttf"):
        try:
            font_manager.fontManager.addfont(str(ttf))
        except Exception:
            pass  # a missing font must never break a build

    matplotlib.rcParams.update({
        "font.family": "sans-serif",
        # "Public Sans SemiBold" is a static 600 cut (assets/fonts/
        # PublicSans-SemiBold.ttf) instanced from the variable font:
        # matplotlib cannot pick a weight out of a variable font and would
        # draw its default, Thin.
        "font.sans-serif": ["Public Sans SemiBold", "Public Sans",
                            "Helvetica Neue", "Arial"],
        "text.color": BLACK,
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "savefig.facecolor": WHITE,
        "axes.edgecolor": BLACK,
        "axes.labelcolor": BLACK,
        "axes.prop_cycle": matplotlib.cycler(color=SERIES),
        "axes.grid": True,
        "axes.grid.axis": "y",           # horizontal gridlines only (design)
        "grid.color": GRID,
        "grid.linewidth": GRID_WIDTH * _PT,
        "axes.linewidth": BASELINE_WIDTH * _PT,   # the ink baseline
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,       # y labels sit outside, no axis line
        "xtick.color": BLACK,
        "ytick.color": BLACK,
        "ytick.major.size": 0,
        "font.size": TICK_SIZE * _PT,
        "xtick.labelsize": TICK_SIZE * _PT,
        "ytick.labelsize": TICK_SIZE * _PT,
        "axes.labelsize": TICK_SIZE * _PT,
        "axes.axisbelow": True,
        "lines.linewidth": LINE_WIDTH * _PT,
        "lines.solid_joinstyle": "round",
        "legend.frameon": False,
        "legend.fontsize": TICK_SIZE * _PT,
        "figure.dpi": 150,
    })


def use():
    """Apply the house style to both plotting libraries."""
    use_plotly()
    use_matplotlib()
