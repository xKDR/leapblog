"""The Leap Journal house chart style.

The rules come from the written dataviz guide (_design/dataviz-style-guide),
except colour, which changed on 2026-12-30 (see _design/design-system.md):

  colour     ink leads; then clay, mist, sage, sand: the thumbnail colours,
             deepened until a line reads on paper. Each has a mid and a pale
             shade for "the same thing, again". Yellow only marks the finding.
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
YELLOW = "#FFCE00"

# ---- colour ---------------------------------------------------------------
# One family with the thumbnails (scripts/make-thumbnails.py): ink on pale
# paper, a few muted colours, and yellow for the finding. Every colour comes
# in three shades:
#   deep   lines, dots and bars: the colour of a series
#   mid    the same thing a second time (last year beside this year)
#   pale   bands and areas behind the data (the thumbnail papers themselves)
# A chart reaches for another shade before it reaches for another colour.
INK, INK_MID, INK_PALE = BLACK, GREY, "#DAD8D0"
CLAY, CLAY_MID, CLAY_PALE = "#843C35", "#CF9D90", "#F3D6CC"   # the blush paper
MIST, MIST_MID, MIST_PALE = "#518FC2", "#A1C2DF", "#D7E7F5"
SAGE, SAGE_MID, SAGE_PALE = "#228161", "#94AC99", "#CFDDD0"   # the sage paper
SAND, SAND_MID, SAND_PALE = "#9F873A", "#C3B797", "#F1E9D6"   # the beige paper
SHADES = {INK: (INK, INK_MID, INK_PALE), CLAY: (CLAY, CLAY_MID, CLAY_PALE),
          MIST: (MIST, MIST_MID, MIST_PALE), SAGE: (SAGE, SAGE_MID, SAGE_PALE),
          SAND: (SAND, SAND_MID, SAND_PALE)}

#: Fixed order, never cycled, never re-ranked per chart. One series is ink.
#: The four colours pass the palette checker on the paper canvas, every pair
#: against every other: colour-blind separation 8.1 at worst (sand against
#: sage; the target is 8), contrast 3:1 or better, so a line needs no help.
#: A sixth series is not a sixth colour: use a mid shade, small multiples or
#: "Other".
SERIES = [INK, CLAY, MIST, SAGE, SAND]
#: Yellow is the finding, as in the thumbnails: one band, one bar or one dot
#: a chart, never a line and never one series among others (1.5:1 on paper).
HIGHLIGHT = YELLOW
#: Diverging values (in/out, up/down): positive mist, negative clay, and a
#: neutral middle (the panel grey), never a colour at zero.
DIVERGING = (MIST, CLAY)
DIVERGING_SCALE = [(0.0, CLAY), (0.5, "#F2F1EC"), (1.0, MIST)]
#: Sequential (magnitude) scale: one blue family, light to dark.
SEQUENTIAL = [(0.0, WHITE), (0.25, MIST_PALE), (0.5, MIST_MID),
              (0.75, MIST), (1.0, "#114B75")]

# The colours before 2026-12-30, kept as names so an older article still
# builds. They no longer stand for Law, Economics and Policy, and a new chart
# should not use them.
PEACH, MUD, JADE, FOREST, SKY, SAPPHIRE = CLAY, CLAY, SAGE, SAGE, MIST, MIST


def shades(colour):
    """(deep, mid, pale) for one of the series colours."""
    return SHADES[colour]


def mark(target, start, end):
    """Mark the finding: a yellow band from `start` to `end` on the x axis,
    behind the data. `target` is a plotly figure or a matplotlib axes."""
    if hasattr(target, "add_vrect"):
        target.add_vrect(x0=start, x1=end, fillcolor=HIGHLIGHT, opacity=0.45,
                         layer="below", line_width=0)
    else:
        target.axvspan(start, end, color=HIGHLIGHT, alpha=0.45, lw=0, zorder=0)
    return target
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
    # A PDF cannot hold an interactive chart. When Quarto is executing the
    # article for its PDF (matplotlib figures are then shown as PDF), a
    # plotly figure is drawn as a vector picture too. Needs kaleido.
    try:
        from IPython import get_ipython
        from matplotlib.figure import Figure
        formatters = get_ipython().display_formatter.formatters
        if Figure in formatters["application/pdf"].type_printers:
            pio.renderers.default = "pdf"
    except Exception:
        pass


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
        # In a PDF, letters are stored as TrueType outlines. matplotlib's own
        # choice (Type 3) is the kind Google Scholar asks publishers to avoid.
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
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
