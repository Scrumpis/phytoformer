"""Independent format inspection with existing system librsvg/cairo.
No scientific computation or figure regeneration; renders the staged SVG only.
"""
import argparse,ctypes as C,ctypes.util,json
import xml.etree.ElementTree as ET
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('svg',type=Path);p.add_argument('out',type=Path)
a=p.parse_args()
if a.out.exists():raise FileExistsError(a.out)
vb=[float(x) for x in ET.parse(a.svg).getroot().attrib['viewBox'].split()]
width=540; height=round(width*vb[3]/vb[2])
r=C.CDLL(ctypes.util.find_library('rsvg-2'))
c=C.CDLL(ctypes.util.find_library('cairo'))
g=C.CDLL(ctypes.util.find_library('gobject-2.0'))
class Rect(C.Structure):_fields_=[(n,C.c_double) for n in ['x','y','width','height']]
r.rsvg_handle_new_from_file.argtypes=[C.c_char_p,C.POINTER(C.c_void_p)];r.rsvg_handle_new_from_file.restype=C.c_void_p
r.rsvg_handle_render_document.argtypes=[C.c_void_p,C.c_void_p,C.POINTER(Rect),C.POINTER(C.c_void_p)];r.rsvg_handle_render_document.restype=C.c_int
c.cairo_image_surface_create.argtypes=[C.c_int,C.c_int,C.c_int];c.cairo_image_surface_create.restype=C.c_void_p
c.cairo_create.argtypes=[C.c_void_p];c.cairo_create.restype=C.c_void_p
c.cairo_set_source_rgb.argtypes=[C.c_void_p,C.c_double,C.c_double,C.c_double]
c.cairo_paint.argtypes=[C.c_void_p]
c.cairo_surface_write_to_png.argtypes=[C.c_void_p,C.c_char_p];c.cairo_surface_write_to_png.restype=C.c_int
c.cairo_destroy.argtypes=[C.c_void_p];c.cairo_surface_destroy.argtypes=[C.c_void_p]
g.g_object_unref.argtypes=[C.c_void_p]
err=C.c_void_p();handle=r.rsvg_handle_new_from_file(str(a.svg.resolve()).encode(),C.byref(err))
assert handle and not err.value,'SVG parse failure'
surface=c.cairo_image_surface_create(0,width,height);context=c.cairo_create(surface)
c.cairo_set_source_rgb(context,1,1,1);c.cairo_paint(context)
assert r.rsvg_handle_render_document(handle,context,C.byref(Rect(0,0,width,height)),C.byref(err)) and not err.value,'SVG render failure'
assert c.cairo_surface_write_to_png(surface,str(a.out.resolve()).encode())==0
g.g_object_unref(handle);c.cairo_destroy(context);c.cairo_surface_destroy(surface)
version='.'.join(str(C.c_uint.in_dll(r,'rsvg_'+x+'_version').value) for x in ['major','minor','micro'])
print(json.dumps({'status':'PASS','renderer':'system librsvg '+version,'svg':str(a.svg.resolve()),'preview':str(a.out.resolve()),'size':[width,height]}))
