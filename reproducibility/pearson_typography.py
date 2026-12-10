"""Finalize Pearson r typography in saved SVGs before exporting every image format.

Uses the recorded native Cairo/librsvg route. Scientific producers and frozen
references are read-only. A regular Arial glyph is explicitly slanted 12 degrees,
as in the existing Extended Data formatting, so missing italic fonts cannot turn
the PNG symbol upright. No model, input data or statistic is recomputed.
"""
import argparse
import ctypes as C
import ctypes.util
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import xml.etree.ElementTree as E

from figures.export_svg import export, font_config

SVG = 'http://www.w3.org/2000/svg'
E.register_namespace('', SVG)
VARIABLE = re.compile(r"(?<=Δ)r|(?<!\w)r(?=\s*[=<>])|(?<=Pearson )r\b|(?<=Pearson's )r\b|(?<=Pearson’s )r\b")


def styles(node, inherited=None):
    result = dict(inherited or {})
    result.update(node.attrib)
    result.update(dict(re.findall(r'([\w-]+)\s*:\s*([^;]+)', node.get('style', ''))))
    return result


def shapes(root):
    """Bind every original non-text element, including all scientific geometry."""
    return hashlib.sha256(json.dumps([
        (n.tag, sorted(n.attrib.items())) for n in root.iter()
        if n.tag.rsplit('}', 1)[-1] not in {'text', 'tspan'}
        and n.get('data-pearson-italic') != 'true'
    ], sort_keys=True).encode()).hexdigest()


class CairoGlyphs:
    def __init__(self):
        self.lib = C.CDLL(ctypes.util.find_library('cairo'))
        def bind(name, args, result):
            fn = getattr(self.lib, name); fn.argtypes = args; fn.restype = result
            return fn
        ptr, num = C.c_void_p, C.c_double
        self.surface = bind('cairo_image_surface_create', [C.c_int, C.c_int, C.c_int], ptr)(0, 1, 1)
        self.context = bind('cairo_create', [ptr], ptr)(self.surface)
        options = bind('cairo_font_options_create', [], ptr)()
        bind('cairo_font_options_set_hint_style', [ptr, C.c_int], None)(options, 1)
        bind('cairo_font_options_set_hint_metrics', [ptr, C.c_int], None)(options, 1)
        bind('cairo_set_font_options', [ptr, ptr], None)(self.context, options)
        bind('cairo_font_options_destroy', [ptr], None)(options)
        self.face = bind('cairo_select_font_face', [ptr, C.c_char_p, C.c_int, C.c_int], None)
        self.size = bind('cairo_set_font_size', [ptr, num], None)
        self.new = bind('cairo_new_path', [ptr], None)
        self.text_path = bind('cairo_text_path', [ptr, C.c_char_p], None)
        self.copy = bind('cairo_copy_path', [ptr], ptr)
        self.free = bind('cairo_path_destroy', [ptr], None)
        self.extents = bind('cairo_text_extents', [ptr, C.c_char_p, ptr], None)
        self.destroy = bind('cairo_destroy', [ptr], None)
        self.destroy_surface = bind('cairo_surface_destroy', [ptr], None)

    def select(self, style):
        family = style.get('font-family', 'Arial').strip(' "\'')
        self.face(self.context, family.encode(), 0, int(style.get('font-weight') in {'bold', '700'}))
        self.size(self.context, float(style.get('font-size', '6').removesuffix('px').removesuffix('pt')))

    def advance(self, text, style):
        self.select(style)
        values = (C.c_double * 6)()
        self.extents(self.context, text.encode(), values)
        return values[4]

    def path(self, style):
        self.select(style); self.new(self.context); self.text_path(self.context, b'r')
        class Header(C.Structure): _fields_ = [('type', C.c_int), ('length', C.c_int)]
        class Point(C.Structure): _fields_ = [('x', C.c_double), ('y', C.c_double)]
        class Datum(C.Union): _fields_ = [('header', Header), ('point', Point)]
        class Path(C.Structure): _fields_ = [('status', C.c_int), ('data', C.POINTER(Datum)), ('count', C.c_int)]
        pointer = self.copy(self.context)
        path = C.cast(pointer, C.POINTER(Path)).contents
        if path.status: raise RuntimeError('Cairo glyph conversion failed')
        commands, index = [], 0
        while index < path.count:
            kind, length = path.data[index].header.type, path.data[index].header.length
            points = [path.data[index + j].point for j in range(1, length)]
            commands.append(['M', 'L', 'C', 'Z'][kind] + ' '.join(f'{p.x:.9g},{p.y:.9g}' for p in points))
            index += length
        self.free(pointer)
        return ' '.join(commands)

    def close(self):
        self.destroy(self.context); self.destroy_surface(self.surface)


def italicize(root, glyphs):
    parents = {child: parent for parent in root.iter() for child in parent}
    inherited = {}
    for node in root.iter(): inherited[node] = styles(node, inherited.get(parents.get(node)))
    before, changes = shapes(root), []
    for node in list(root.iter('{' + SVG + '}text')):
        if node.get('data-pearson-finalized') == 'true': continue
        text = ''.join(node.itertext())
        indices = {m.start() for m in VARIABLE.finditer(text)}
        style = inherited[node]
        if text == 'r' and style.get('font-style') in {'italic', 'oblique'}: indices.add(0)
        offset = len(node.text or '')
        for child in node:
            value = ''.join(child.itertext())
            if value == 'r' and inherited[child].get('font-style') in {'italic', 'oblique'}: indices.add(offset)
            offset += len(value) + len(child.tail or '')
        if not indices: continue
        if any(text[i] != 'r' for i in indices): raise ValueError('Unexpected correlation symbol')
        parent = parents[node]
        x, y = float(node.get('x', '0')), float(node.get('y', '0'))
        advance = glyphs.advance(text, style)
        anchor = style.get('text-anchor', 'start')
        x -= advance * {'start': 0, 'middle': .5, 'end': 1}[anchor]
        paths = []
        for index in sorted(indices):
            left = x + glyphs.advance(text[:index], style)
            attributes = {k: v for k, v in node.attrib.items()
                          if k not in {'x', 'y', 'textLength', 'lengthAdjust', 'id', 'text-anchor', 'transform'}}
            scale = 1.
            if text == 'r' and node.get('textLength'):
                scale = float(node.get('textLength').removesuffix('px')) / glyphs.advance('r', style)
            attributes.update(d=glyphs.path(style),
                transform=f"{node.get('transform', '')} translate({left:.12g},{y:.12g}) skewX(-12) scale({scale:.12g},1)".strip(),
                **{'data-pearson-italic': 'true', 'aria-label': 'r'})
            # svglite's global stylesheet strokes paths by default. A glyph must
            # have text fill and no outline, or it becomes visibly too heavy.
            attributes['style'] = node.get('style', '') + ';fill:' + style.get('fill', '#000000') + ';stroke:none'
            paths.append(E.Element('{' + SVG + '}path', attributes))
        position = list(parent).index(node)
        if text == 'r':
            paths[0].tail = node.tail
            parent.remove(node)
        else:
            # Retain the exact text layout/advance while hiding only replaced symbols.
            # Cairo paths are siblings, so this also works for SVG 1.1 tspans.
            for child in list(node): node.remove(child)
            node.text = text[:min(indices)]
            for index, stop in zip(sorted(indices), sorted(indices)[1:] + [len(text)]):
                span = E.SubElement(node, '{' + SVG + '}tspan', {'fill-opacity': '0'})
                span.text = 'r'; span.tail = text[index + 1:stop]
            node.set('data-pearson-finalized', 'true')
            position += 1
        for count, path in enumerate(paths): parent.insert(position + count, path)
        changes.append({'label': text, 'symbols': len(paths), 'representation': 'Arial outline, explicit 12-degree oblique'})
    if shapes(root) != before: raise AssertionError('Non-text scientific geometry changed')
    return {'changes': changes, 'non_text_sha256_before': before, 'non_text_sha256_after': shapes(root)}


def finalize(source, destination, fonts, pixel_fit_white=False):
    source, destination, fonts = Path(source).resolve(), Path(destination).absolute(), Path(fonts).resolve()
    if destination.exists() or destination.is_symlink(): raise FileExistsError(destination)
    if destination.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError('Generate into a fresh directory outside source')
    if not source.is_dir(): raise FileNotFoundError(source)
    with tempfile.TemporaryDirectory(prefix='pearson-fonts-') as temp:
        os.environ['FONTCONFIG_FILE'] = str(font_config(fonts, Path(temp) / 'fonts.conf'))
        glyphs = CairoGlyphs()
        try:
            shutil.copytree(source, destination)
            records = {}
            for path in sorted(destination.rglob('*.svg')):
                root = E.parse(path).getroot(); record = italicize(root, glyphs)
                if not record['changes']: continue
                record['source_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
                E.ElementTree(root).write(path, encoding='unicode', xml_declaration=True)
                # Copies are scratch outputs from the new producer run, never references.
                for ext in ['pdf', 'png']: path.with_suffix('.' + ext).unlink(missing_ok=True)
                export(path, pixel_fit_white=pixel_fit_white)
                record['outputs'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in [path, path.with_suffix('.pdf'), path.with_suffix('.png')]}
                records[path.relative_to(destination).as_posix()] = record
            (destination / 'pearson_typography.json').write_text(json.dumps(records, indent=2) + '\n')
            manifest = destination / 'render.json'
            if manifest.is_file():
                record = json.loads(manifest.read_text())
                record['presentation_correction'] = 'pearson_typography.json'
                record['outputs'] = {str(p.relative_to(destination)): hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in destination.rglob('*') if p.is_file() and p != manifest}
                manifest.write_text(json.dumps(record, indent=2) + '\n')
        finally: glyphs.close()
    return records


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--font-dir', type=Path, required=True)
    p.add_argument('--pixel-fit-white', action='store_true', help='Use the recorded Fig2/ED5 raster scaling policy')
    a = p.parse_args()
    result = finalize(a.source, a.out, a.font_dir, a.pixel_fit_white)
    print(f'Finalized {len(result)} SVGs and their PDF/PNG outputs; scientific geometry unchanged')
