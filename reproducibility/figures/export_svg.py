"""Native librsvg/Cairo export only; no scientific calculations or font substitution."""
import argparse
import ctypes as C
import ctypes.util
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as E
from xml.sax.saxutils import escape


def font_config(directory, target):
    directory = Path(directory).resolve()
    for name in ['arial.ttf', 'ArialBold.ttf']:
        if not (directory / name).is_file(): raise FileNotFoundError(directory / name)
    target.write_text('<fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
                      '<dir>' + escape(str(directory)) + '</dir><cachedir>/tmp/phytoformer-fontconfig-cache</cachedir></fontconfig>')
    return target


def export(path, dpi=450, pixel_fit_white=False):
    path = Path(path)
    root = E.parse(path).getroot()
    if root.get('viewBox'):
        _, _, width, height = map(float, root.get('viewBox').split())
    else:
        width = float(root.get('width').removesuffix('pt')); height = float(root.get('height').removesuffix('pt'))
    for ext in ['pdf', 'png']:
        if os.path.lexists(path.with_suffix('.' + ext)): raise FileExistsError(path.with_suffix('.' + ext))
    rsvg = C.CDLL(ctypes.util.find_library('rsvg-2')); cairo = C.CDLL(ctypes.util.find_library('cairo'))
    ptr = C.c_void_p; d = C.c_double
    class Box(C.Structure): _fields_ = [('x', d), ('y', d), ('width', d), ('height', d)]
    def bind(lib, name, args, ret):
        f = getattr(lib, name); f.argtypes = args; f.restype = ret; return f
    load = bind(rsvg, 'rsvg_handle_new_from_file', [C.c_char_p, ptr], ptr)
    setdpi = bind(rsvg, 'rsvg_handle_set_dpi', [ptr, d], None)
    render = bind(rsvg, 'rsvg_handle_render_document', [ptr, ptr, C.POINTER(Box), ptr], C.c_int)
    pdf = bind(cairo, 'cairo_pdf_surface_create', [C.c_char_p, d, d], ptr)
    img = bind(cairo, 'cairo_image_surface_create', [C.c_int, C.c_int, C.c_int], ptr)
    create = bind(cairo, 'cairo_create', [ptr], ptr)
    scale = bind(cairo, 'cairo_scale', [ptr, d, d], None)
    finish = bind(cairo, 'cairo_surface_finish', [ptr], None)
    png = bind(cairo, 'cairo_surface_write_to_png', [ptr, C.c_char_p], C.c_int)
    destroy = bind(cairo, 'cairo_destroy', [ptr], None)
    sdestroy = bind(cairo, 'cairo_surface_destroy', [ptr], None)
    handle = load(str(path).encode(), None)
    if not handle: raise RuntimeError('librsvg could not read ' + str(path))
    if not pixel_fit_white: setdpi(handle, 72)
    for ext in ['pdf', 'png']:
        target = path.with_suffix('.' + ext); ratio = dpi / 72 if ext == 'png' else 1
        surface = img(0, round(width * ratio), round(height * ratio)) if ext == 'png' else pdf(str(target).encode(), width, height)
        ctx = create(surface)
        if pixel_fit_white:
            color = bind(cairo, 'cairo_set_source_rgb', [ptr,d,d,d], None)
            paint = bind(cairo, 'cairo_paint', [ptr], None)
            color(ctx,1,1,1);paint(ctx)
        scale(ctx, round(width*ratio)/width if pixel_fit_white and ext=='png' else ratio,
              round(height*ratio)/height if pixel_fit_white and ext=='png' else ratio)
        if not render(handle, ctx, C.byref(Box(0, 0, width, height)), None): raise RuntimeError('librsvg rendering failed')
        if ext == 'png' and png(surface, str(target).encode()) != 0: raise RuntimeError('Cairo PNG export failed')
        finish(surface); destroy(ctx); sdestroy(surface)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder', type=Path, required=True)
    p.add_argument('--font-dir', type=Path, required=True)
    p.add_argument('--pixel-fit-white',action='store_true',help='Recorded Fig2/ED5 export: white canvas and rounded per-axis raster scaling')
    a = p.parse_args()
    files = sorted(a.folder.glob('*.svg'))
    if not files: p.error('No top-level SVGs in folder')
    # Preflight every output before opening a rendering library or producing any file.
    for src in files:
        for ext in ['pdf', 'png']:
            if os.path.lexists(src.with_suffix('.' + ext)): p.error('Refusing existing export: ' + str(src.with_suffix('.' + ext)))
    with tempfile.TemporaryDirectory(prefix='phytoformer-fonts-') as temp:
        os.environ['FONTCONFIG_FILE'] = str(font_config(a.font_dir, Path(temp) / 'fonts.conf'))
        for src in files: export(src,pixel_fit_white=a.pixel_fit_white)


if __name__ == '__main__': main()
