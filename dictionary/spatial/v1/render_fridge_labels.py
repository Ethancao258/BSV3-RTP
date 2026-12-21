"""Render the approved label fixture using vector glyph outlines and official tag images."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm


class PathPen(BasePen):
    def __init__(self, glyph_set, path):
        super().__init__(glyph_set)
        self.path = path
    def _moveTo(self, p):
        self.path.moveTo(*p)
    def _lineTo(self, p):
        self.path.lineTo(*p)
    def _curveToOne(self, a, b, c):
        self.path.curveTo(*a, *b, *c)
    def _closePath(self):
        self.path.close()
    def _endPath(self):
        pass


def render(profile, marker_dir, output, fonts_dir):
    standard = profile["standard"]
    layout = standard["layout"]
    g = layout["pilot_geometry"]
    w, h = standard["editable"]["paper_mm"]
    font_index = g["font_face_index"]
    fonts = {k: TTFont(Path(fonts_dir) / name, fontNumber=font_index)
             for k, name in g["font_files"].items()}
    for k, font in fonts.items():
        if hashlib.sha256((Path(fonts_dir) / g["font_files"][k]).read_bytes()).hexdigest() != g["font_sha256"][k]:
            raise ValueError("Font digest mismatch")
    cv = canvas.Canvas(str(output), pagesize=(w*mm, h*mm), pageCompression=1)
    cv.setTitle("BSVT FR01 | TAR label print")
    for tag in profile["tags"]:
        pos = tag["position"]; side = pos[1]
        x, y = g["x_mm"][side], g["y_mm"][pos[0]]
        extent = g["marker_mm"]; module = extent / 8
        source = Path(marker_dir) / f"tag36_11_{tag['id']:05d}.png"
        raw = source.read_bytes()
        expected = tag["official_png_sha256"]
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Marker digest mismatch")
        im = Image.open(source).convert("L")
        if im.size != (10,10):
            raise ValueError("Bad upstream marker extent")
        # Rotate the upstream original by 180 degrees to match existing pilot orientation.
        im = im.crop((1,1,9,9)).rotate(g["official_marker_rotation_deg"])
        cv.setFillColorRGB(0,0,0)
        marker_path = cv.beginPath()
        for r in range(8):
            for c in range(8):
                if im.getpixel((c,r)) == 0:
                    marker_path.rect((x+c*module)*mm,(h-y-(r+1)*module)*mm,module*mm,module*mm)
        cv.drawPath(marker_path,stroke=0,fill=1,fillMode=1)
        quiet = (x-module, y-module, x+extent+module, y+extent+module)
        boxes = []
        lines = tag["print_lines"]
        keys = ["brand","part","position","id","asset","phy","site","warning"]
        assert len(lines) == len(keys)
        editable = standard["editable"]
        site = profile["site_example"]
        assert lines[0] == editable["brand"]
        assert lines[3] == str(tag["id"]) and lines[5] == tag["phy"]
        assert lines[4] == f"{site['zone_name']} {site['asset']}"
        assert lines[6] == f"{site['site_code']} / {site['alias']}"
        assert lines[7] == editable["instruction"]+g["warning_separator"]+editable["warning"]
        for key, line in zip(keys, lines):
            font = fonts["bold" if key in g["bold_fields"] else "regular"]
            gs, cmap = font.getGlyphSet(), font.getBestCmap()
            size = layout["font_pt"][key]
            scale = size/font["head"].unitsPerEm
            glyphs = [gs[cmap[ord(ch)]] for ch in line]
            length = sum(glyph.width for glyph in glyphs)*scale
            center = g["footer_center_x_mm"] if key in ("site","warning") else g["text_center_x_mm"][side]
            base = (h-g["baseline_from_top_mm"][key])*mm
            cursor = center*mm-length/2
            bounds = []
            for glyph in glyphs:
                bp = BoundsPen(gs); glyph.draw(bp)
                if bp.bounds:
                    a,b,c,d=bp.bounds
                    bounds.append(((cursor+a*scale)/mm,h-(base+d*scale)/mm,(cursor+c*scale)/mm,h-(base+b*scale)/mm))
                    cv.saveState(); cv.translate(cursor,base); cv.scale(scale,scale)
                    path = cv.beginPath(); glyph.draw(PathPen(gs,path))
                    cv.drawPath(path, stroke=0, fill=1, fillMode=1)
                    cv.restoreState()
                cursor += glyph.width*scale
            rect = (min(b[0] for b in bounds),min(b[1] for b in bounds),max(b[2] for b in bounds),max(b[3] for b in bounds))
            def intersects(a,b):
                return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]
            if min(rect[0],rect[1],w-rect[2],h-rect[3]) < layout["margin_mm"]-0.01 or intersects(rect,quiet) or any(intersects(rect,b) for b in boxes):
                raise ValueError(f"Tag {tag['id']} {key}: text outside safe layout {rect}")
            boxes.append(rect)
        cv.showPage()
    cv.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("profile",type=Path)
    parser.add_argument("marker_dir",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--fonts-dir",type=Path,default=Path("/usr/share/fonts/opentype/noto"))
    args = parser.parse_args()
    render(json.loads(args.profile.read_text()),args.marker_dir,args.output,args.fonts_dir)
