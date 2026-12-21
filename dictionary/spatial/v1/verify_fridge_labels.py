"""Verify the rendered marker against original upstream pixels and quiet zone."""
import argparse
import json
from pathlib import Path
import fitz
import numpy as np
from PIL import Image

def verify(profile, markers, pdf):
    g=profile["standard"]["layout"]["pilot_geometry"]
    w,h=profile["standard"]["editable"]["paper_mm"]
    d=fitz.open(pdf)
    assert len(d)==len(profile["tags"])
    count=0
    for page,tag in zip(d,profile["tags"]):
        assert abs(page.rect.width*25.4/72-w)<0.001
        assert abs(page.rect.height*25.4/72-h)<0.001
        pos=tag["position"]
        x,y=g["x_mm"][pos[1]],g["y_mm"][pos[0]]
        e=g["marker_mm"]; m=e/8
        pattern=np.array(Image.open(markers/f"tag36_11_{tag['id']:05d}.png").convert("L").crop((1,1,9,9)).rotate(g["official_marker_rotation_deg"]))<128
        for dpi in (203,300):
            pix=page.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY)
            a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
            k=dpi/25.4
            xs=[int((x+m*(c+.5))*k) for c in range(8)]
            ys=[int((y+m*(r+.5))*k) for r in range(8)]
            assert np.array_equal(a[np.ix_(ys,xs)]<128,pattern),tag["id"]
            def box(l,t,r,b):
                return a[int(np.ceil(t*k)):int(np.floor(b*k)),int(np.ceil(l*k)):int(np.floor(r*k))]
            q=m-.25
            for coords in [(x-q,y-q,x+e+q,y-.25),(x-q,y+e+.25,x+e+q,y+e+q),(x-q,y-.25,x-.25,y+e+.25),(x+e+.25,y-.25,x+e+q,y+e+.25)]:
                assert box(*coords).min()>245,(tag["id"],coords)
            count+=1
    print(f"{len(d)} pages; {count} raster marker and quiet-zone comparisons passed. Detector and physical print testing separate.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("profile",type=Path);p.add_argument("markers",type=Path);p.add_argument("pdf",type=Path)
    a=p.parse_args();verify(json.loads(a.profile.read_text()),a.markers,a.pdf)
