"""The Leap Journal house chart style.

Every value traces to the Figma design: the article-page figure block
(beige card, white plot panel, horizontal gridlines only, small dark
markers) and the brand palette. Series colours are brand yellow plus the
dark supplementary colours — the design's scholarly-muted line palette —
with the bright topic colours as overflow.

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

#: Line/series order per the design's poverty chart: yellow, then darks.
SERIES = [YELLOW, SAPPHIRE, MUD, FOREST, SKY, PEACH, JADE]
GRID = "#DED9CC"          # hairline gridlines on the white panel

_FONTS_DIR = Path(__file__).resolve().parent.parent.parent / "assets" / "fonts"
FONT_UI = "Public Sans, Helvetica Neue, Arial, sans-serif"


def use_plotly():
    """Register and set the 'leap' plotly template as default."""
    import plotly.graph_objects as go
    import plotly.io as pio

    pio.templates["leap"] = go.layout.Template(
        layout=dict(
            font=dict(family=FONT_UI, size=14, color=BLACK),
            paper_bgcolor=WHITE,
            plot_bgcolor=WHITE,
            colorway=SERIES,
            xaxis=dict(showgrid=False, linecolor=BLACK, linewidth=1,
                       ticks="outside", tickcolor=GREY, ticklen=4,
                       showspikes=True, spikemode="across",
                       spikedash="dot", spikethickness=1, spikecolor=GREY),
            yaxis=dict(showgrid=True, gridcolor=GRID, gridwidth=1,
                       zeroline=False, showline=False,
                       showspikes=True, spikemode="across",
                       spikedash="dot", spikethickness=1, spikecolor=GREY),
            hovermode="x unified",
            hoverlabel=dict(font=dict(family=FONT_UI, size=13)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02,
                        xanchor="left", x=0, font=dict(size=13)),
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
        "font.sans-serif": ["Public Sans", "Helvetica Neue", "Arial"],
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
        "grid.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,       # y labels float, like the design
        "xtick.color": BLACK,
        "ytick.color": BLACK,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "axes.axisbelow": True,
        "lines.linewidth": 2.2,
        "lines.markersize": 5,
        "legend.frameon": False,
        "legend.fontsize": 11,
        "figure.dpi": 150,
    })


def use():
    """Apply the house style to both plotting libraries."""
    use_plotly()
    use_matplotlib()
