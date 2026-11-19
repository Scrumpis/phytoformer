"""Open-font defaults for new research plots; canonical artwork has its own renderer."""
import os
from pathlib import Path
from matplotlib import font_manager


def family():
    directory=os.environ.get('PHYTOFORMER_ARIAL_DIR')
    selected=os.environ.get('PHYTOFORMER_PLOT_FONT', 'Arial' if directory else 'Liberation Sans')
    if selected=='Arial' and directory:
        for name in ['arial.ttf','ArialBold.ttf']:
            path=Path(directory)/name
            if not path.is_file():raise FileNotFoundError('Licensed external font required: '+str(path))
            font_manager.fontManager.addfont(str(path))
    # Reject implicit font substitution. An external installed Arial is also supported.
    try:
        font_manager.findfont(font_manager.FontProperties(family=selected),fallback_to_default=False)
    except ValueError as e:
        raise ValueError('Required font not installed: '+selected+
                         '. Install it in the plotting environment or explicitly select an installed font with PHYTOFORMER_PLOT_FONT.') from e
    return selected
