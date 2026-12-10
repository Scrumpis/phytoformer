"""Shared manuscript typography and Matplotlib export with explicit italic glyphs."""
import os
from pathlib import Path
import re

from matplotlib import pyplot as plt, font_manager
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from matplotlib.text import Text
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

ROOT = next(p for p in Path(__file__).resolve().parents if (p/'plots/fig1_theme.R').is_file())


def outlined_correlation(fig, artist, wording, index):
    """Preserve the old label centre/rotation; outline Arial with only r italic."""
    renderer = fig.canvas.get_renderer()
    centre = artist.get_window_extent(renderer).get_points().mean(axis=0)
    font = font_manager.FontProperties(fname=str(Path(os.environ['PHYTOFORMER_ARIAL_DIR'])/'arial.ttf'), size=artist.get_fontsize())
    cursor = 0.
    paths = []
    # Only standalone r is mathematical; letters in ordinary words stay roman.
    for part in re.split(r'(\br\b|(?<=Δ)r)', wording):
        if not part:
            continue
        path = TextPath((0, 0), part, prop=font, size=artist.get_fontsize())
        transform = Affine2D().skew_deg(12, 0) if part == 'r' else Affine2D()
        paths.append(transform.translate(cursor, 0).transform_path(path))
        advance = renderer.get_text_width_height_descent(part, font, ismath=False)[0]
        cursor += advance * 72 / fig.dpi
    path = MPath.make_compound_path(*paths)
    path = Affine2D().rotate_deg(float(artist.get_rotation())).transform_path(path)
    bounds = path.get_extents()
    centre_points = centre * 72 / fig.dpi
    transform = (Affine2D().translate(centre_points[0]-(bounds.x0+bounds.x1)/2,
                                      centre_points[1]-(bounds.y0+bounds.y1)/2)
                 .scale(1/(fig.get_figwidth()*72), 1/(fig.get_figheight()*72)))
    patch = PathPatch(path, transform=transform+fig.transFigure,
                      facecolor=artist.get_color(), edgecolor='none', clip_on=False,
                      zorder=artist.get_zorder())
    patch.set_gid(f'formatted_correlation_{index}')
    fig.add_artist(patch)
    artist.set_visible(False)
    return dict(before=artist.get_text(), after=wording,
                italic_symbols=['r'], font='Arial', representation='vector outline')


def export(fig, out, number, dpi):
    """Render the final figure, with explicit glyphs for every mathematical r."""
    out = Path(out)
    fig.canvas.draw()
    for index, text in enumerate(fig.findobj(match=Text)):
        wording = text.get_text()
        if text.get_visible() and ('Pearson' in wording or wording == 'Δr'):
            wording = wording.replace('$r$', 'r')
            outlined_correlation(fig, text, wording, index)
    for ext in ['svg', 'pdf', 'png']:
        fig.savefig(out/f'Extended_data_fig{number}.{ext}', dpi=dpi, bbox_inches='tight')
    plt.close(fig)
