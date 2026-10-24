from pathlib import Path
import os,math,xml.etree.ElementTree as ET,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
os.environ['FONTCONFIG_FILE']=str(ROOT.parent/'plots/fontconfig-phytoformer.conf')
import gi,cairo
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
records=[]
for stem in ['Extended_Data_scratch_vs_fine_tuning']:
 source=ROOT/(stem+'.svg');data=source.read_bytes();xml=ET.fromstring(data)
 w=float(xml.attrib['width'].removesuffix('pt'));h=float(xml.attrib['height'].removesuffix('pt'))
 handle=Rsvg.Handle.new_from_data(data);rect=Rsvg.Rectangle();rect.x=0;rect.y=0;rect.width=w;rect.height=h
 pdf=cairo.PDFSurface(str(ROOT/(stem+'.pdf')),w,h);ctx=cairo.Context(pdf);ctx.set_source_rgb(1,1,1);ctx.paint();assert handle.render_document(ctx,rect);pdf.finish()
 scale=450/72;pw=round(w*scale);ph=round(h*scale)
 surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,pw,ph);ctx=cairo.Context(surface);ctx.set_source_rgb(1,1,1);ctx.paint();ctx.scale(pw/w,ph/h);assert handle.render_document(ctx,rect);surface.write_to_png(str(ROOT/(stem+'.png')));surface.finish()
 assert source.read_bytes()==data
 records.append(dict(stem=stem,pdf_page_points=[w,h],png_pixels=[pw,ph],dpi=450,source_svg_unchanged=True,pdf_sha256=hashlib.sha256((ROOT/(stem+'.pdf')).read_bytes()).hexdigest(),png_sha256=hashlib.sha256((ROOT/(stem+'.png')).read_bytes()).hexdigest()))
(ROOT/'export_validation.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(records,indent=2))
