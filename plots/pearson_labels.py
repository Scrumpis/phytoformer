"""Presentation-only Pearson symbols for unchanged, sealed Python producers."""
import re


def italic_r(label):
    """Preserve words/numbers and existing math; italicize correlation symbols only."""
    parts = re.split(r'(\$[^$]*\$)', label)
    for i in range(0, len(parts), 2):
        text = parts[i]
        text = re.sub(r"(Pearson(?:['’]s)?\s+)[rR]\b", lambda m: m[1] + r'$\mathit{r}$', text)
        text = re.sub(r'(?<=Δ)r\b|(?<!\w)r(?=\s*=)', lambda m: r'$\mathit{r}$', text)
        if text.strip() == 'r': text = text.replace('r', r'$\mathit{r}$')
        parts[i] = text
    return ''.join(parts)


def install():
    from matplotlib.figure import Figure
    from matplotlib.text import Text
    original = Figure.savefig
    def savefig(figure, *args, **kwargs):
        changed = []
        for artist in figure.findobj(match=Text):
            before = artist.get_text(); after = italic_r(before)
            if before != after:
                changed.append((artist, before)); artist.set_text(after)
        try: return original(figure, *args, **kwargs)
        finally:
            for artist, before in changed: artist.set_text(before)
    Figure.savefig = savefig
    return original
