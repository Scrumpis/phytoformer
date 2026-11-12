"""Existing documented secondary native librsvg/Cairo export, no numerical analysis."""
from pathlib import Path
import ctypes as C,ctypes.util,json,os
H=Path(__file__).resolve().parents[1];R=H.parents[1]
def export(path,w,h):
    rsvg=C.CDLL(ctypes.util.find_library('rsvg-2'));cairo=C.CDLL(ctypes.util.find_library('cairo'));ptr=C.c_void_p;d=C.c_double
    class Box(C.Structure):_fields_=[('x',d),('y',d),('width',d),('height',d)]
    def bind(lib,name,args,ret):
        f=getattr(lib,name);f.argtypes=args;f.restype=ret;return f
    load=bind(rsvg,'rsvg_handle_new_from_file',[C.c_char_p,ptr],ptr);dpi=bind(rsvg,'rsvg_handle_set_dpi',[ptr,d],None)
    render=bind(rsvg,'rsvg_handle_render_document',[ptr,ptr,C.POINTER(Box),ptr],C.c_int)
    pdf=bind(cairo,'cairo_pdf_surface_create',[C.c_char_p,d,d],ptr);img=bind(cairo,'cairo_image_surface_create',[C.c_int,C.c_int,C.c_int],ptr)
    create=bind(cairo,'cairo_create',[ptr],ptr);scale=bind(cairo,'cairo_scale',[ptr,d,d],None)
    finish=bind(cairo,'cairo_surface_finish',[ptr],None);png=bind(cairo,'cairo_surface_write_to_png',[ptr,C.c_char_p],C.c_int)
    destroy=bind(cairo,'cairo_destroy',[ptr],None);sdestroy=bind(cairo,'cairo_surface_destroy',[ptr],None)
    handle=load(str(path).encode(),None);assert handle;dpi(handle,72)
    for ext in ['pdf','png']:
        target=path.with_suffix('.'+ext);assert not target.exists(),target
        ratio=450/72 if ext=='png' else 1
        surface=img(0,round(w*ratio),round(h*ratio)) if ext=='png' else pdf(str(target).encode(),w,h)
        ctx=create(surface);scale(ctx,ratio,ratio);assert render(handle,ctx,C.byref(Box(0,0,w,h)),None)
        if ext=='png':assert png(surface,str(target).encode())==0
        finish(surface);destroy(ctx);sdestroy(surface)
def main():
    assert os.environ.get('FONTCONFIG_FILE')==str(R/'plots/fontconfig-phytoformer.conf')
    import xml.etree.ElementTree as E
    for path in sorted((H/'figures').glob('*.svg')):
        r=E.parse(path).getroot();_,_,w,h=map(float,r.get('viewBox').split());export(path,w,h)
    print('PASS native original-fontconfig SVG->PDF/450dpi PNG export; no old files written')
if __name__=='__main__':main()
