import os
"""Formatting at figure-generation time; no modification of exported SVG/PDF.

Draw the original once with its original SVG layout, freeze those axes and export
bounds, then change only requested text artists. Data artists are hashed before
and after. Italic r uses the project's Arial glyph with an explicit 12-degree
oblique transform, avoiding font substitution when Arial Italic is unavailable.
"""
from pathlib import Path
import hashlib
import json
import re

import numpy as np
from matplotlib import pyplot as plt, font_manager
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from matplotlib.text import Text
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

ROOT = next(p for p in Path(__file__).resolve().parents if (p/'plots/fig1_theme.R').is_file())


def data_state(fig):
    def array(a):
        a = np.ma.asarray(a)
        return {'values': np.asarray(a.data).tolist(), 'mask': np.ma.getmaskarray(a).tolist()}
    state = []
    for ax in fig.axes:
        state.append(dict(limits=[list(ax.get_xlim()), list(ax.get_ylim())],
            scales=[ax.get_xscale(), ax.get_yscale()],
            ticks=[array(ax.get_xticks()), array(ax.get_yticks())],
            lines=[dict(x=array(l.get_xdata()), y=array(l.get_ydata()),
                        color=l.get_color(), lw=l.get_linewidth(), ls=l.get_linestyle()) for l in ax.lines],
            collections=[dict(paths=[array(p.vertices) for p in c.get_paths()],
                              offsets=array(c.get_offsets()), values=None if c.get_array() is None else array(c.get_array()),
                              clim=c.get_clim(), colors=array(c.get_facecolors()),
                              edges=array(c.get_edgecolors()), widths=array(c.get_linewidths())) for c in ax.collections],
            patches=[dict(path=array(p.get_path().vertices), color=p.get_facecolor(),
                          edge=p.get_edgecolor(), width=p.get_linewidth()) for p in ax.patches]))
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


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
    out = Path(out)
    baseline = out/'baseline'
    baseline.mkdir(exist_ok=True)
    name = f'Extended_data_fig{number}'
    captured = []

    def capture(event):
        # The first SVG draw occurs before tight-bbox cropping. Its renderer
        # supplies precisely the original vector metrics and layout.
        if not captured:
            captured.append(dict(positions=[a.get_position().frozen() for a in fig.axes],
                text_positions=[(t, t.get_position()) for t in fig.texts],
                bbox=fig.get_tightbbox(event.renderer).padded(.1).frozen()))

    hook = fig.canvas.mpl_connect('draw_event', capture)
    fig.savefig(baseline/(name+'.svg'), bbox_inches='tight')
    fig.canvas.mpl_disconnect(hook)
    assert len(captured) == 1
    frozen = captured[0]
    if fig.get_layout_engine() is not None:
        fig.set_layout_engine('none')
    for ax, position in zip(fig.axes, frozen['positions']):
        ax.set_axes_locator(None)
        ax.set_position(position, which='both')
    for text, position in frozen['text_positions']:
        text.set_position(position)
    fig.set_dpi(72)
    fig.canvas.draw()
    original_data = data_state(fig)
    changes = []
    panel_positions = {}
    if number in [2, 4]:
        font_manager.fontManager.addfont(str(Path(os.environ['PHYTOFORMER_ARIAL_DIR'])/'ArialBold.ttf'))
        for ax in fig.axes:
            title = ax._left_title
            if re.match(r'^[abc]  ', title.get_text()):
                letter = title.get_text()[0]
                panel_positions[letter] = list(title.get_position())
                changes.append(dict(before=title.get_text(), after=letter,
                                    position_unchanged=True, weight='bold'))
                title.set_text(letter)
                title.set_fontproperties(font_manager.FontProperties(
                    fname=str(Path(os.environ['PHYTOFORMER_ARIAL_DIR'])/'ArialBold.ttf'), size=title.get_fontsize(), weight='bold'))
    if number == 6:
        letters = {t.get_text(): t for ax in fig.axes for t in ax.texts if t.get_text() in ['a', 'b', 'c']}
        assert set(letters) == {'a', 'b', 'c'}
        target = letters['a'].get_transform().transform(letters['a'].get_position())[1]
        assert abs(target-letters['b'].get_transform().transform(letters['b'].get_position())[1]) < 1e-9
        c = letters['c']
        before = c.get_position()
        display = c.get_transform().transform(before)
        after = c.get_transform().inverted().transform((display[0], target))
        c.set_position(after)
        for t in letters.values():
            t.set_fontweight('bold')
        changes.append(dict(panel='c', before=list(before), after=list(after),
                            a_b_positions_unchanged=True, aligned_display_y=float(target)))
    for text in fig.findobj(match=Text):
        original = text.get_text()
        if text.get_visible() and ('Pearson' in original or original == 'Δr'):
            wording = re.sub(r"Pearson(?:['’]s)?\s+r", "Pearson's r", original)
            changes.append(outlined_correlation(fig, text, wording, len(changes)))
    fig.canvas.draw()
    assert data_state(fig) == original_data, 'Non-text data artist changed'
    for ax, position in zip(fig.axes, frozen['positions']):
        assert np.allclose(ax.get_position().bounds, position.bounds, rtol=0, atol=1e-12)
    for ext in ['svg', 'pdf', 'png']:
        fig.savefig(out/(name+'.'+ext), dpi=dpi, bbox_inches=frozen['bbox'])
    record = dict(figure=number, changes=changes, data_artist_sha256_before=original_data,
        data_artist_sha256_after=data_state(fig), axes_positions_unchanged=True,
        original_tight_bbox_inches=list(frozen['bbox'].bounds),
        original_panel_letter_positions=panel_positions,
        export_dimensions_points=[frozen['bbox'].width*72, frozen['bbox'].height*72],
        baseline_svg=str(baseline/(name+'.svg')),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (out/(name+'_formatting.json')).write_text(json.dumps(record, indent=2)+'\n')
    plt.close(fig)
