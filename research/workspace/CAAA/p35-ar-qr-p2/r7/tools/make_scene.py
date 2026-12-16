"""Synthetic camera scene. No real inventory or actual camera."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=ROOT/'tests/demo_labels'; canvas=Image.new('RGB',(1200,720),'#253a32');d=ImageDraw.Draw(canvas)
 d.rectangle((0,560,1200,720),fill='#172822');d.rectangle((0,554,1200,562),fill='#829087')
 for i,(name,c) in enumerate(zip(('DEMOJ1','DEMOS1','DEMOP1'),('#b6bc76','#c4975b','#a77c60'))):
  x=80+i*392;d.rounded_rectangle((x+78,85,x+242,153),radius=12,fill='#abb7b1');d.rounded_rectangle((x,140,x+320,550),radius=40,fill=c);d.rounded_rectangle((x+20,240,x+300,522),radius=8,fill='#f4f2e7');qr=Image.open(p/(name+'.png')).convert('RGB').resize((246,246),Image.Resampling.NEAREST);canvas.paste(qr,(x+37,258))
 canvas.save(ROOT/'web/demo-scene.png');canvas.save(p/'scene.png')
if __name__=='__main__':main()
