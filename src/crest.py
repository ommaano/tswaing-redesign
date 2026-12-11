# Cut the header crest (assets/crest.png) out of the full logo (assets/logo.png): python3 src/crest.py
# Keeps the whole shield, drops the coloured swoosh that runs behind its right side, and fills the shield's white parts.
from PIL import Image
from collections import deque
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=Image.open(ROOT+'/assets/logo.png').convert('RGBA');P=src.load()
AX=196            # mirror: pixel x <-> AX-x (axis at 98.5, measured from the shield's clean bottom rows)
X0,X1,Y0,Y1=44,152,20,179   # work box (inclusive), wider than the shield
T=40              # alpha below this counts as see-through
# 1) outside of the left half: flood fill from the box's left, top and bottom edges, staying at x<=98
out=set();q=deque()
for y in range(Y0,Y1+1): q.append((X0,y))
for x in range(X0,99): q.append((x,Y0)); q.append((x,Y1))
while q:
  x,y=q.popleft()
  if (x,y) in out or not(X0<=x<=98 and Y0<=y<=Y1) or P[x,y][3]>=T: continue
  out.add((x,y)); q.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
def outside(x,y): return (x,y) in out if x<=98 else (AX-x,y) in out
W,H=X1-X0+1,Y1-Y0+1
dst=Image.new('RGBA',(W,H),(0,0,0,0));D=dst.load()
for y in range(Y0,Y1+1):
  for x in range(X0,X1+1):
    if outside(x,y): continue
    r,g,b,a=P[x,y]
    # right-hand rim pixels: the swoosh sits right behind them, so take the clean left rim instead
    if x>=99:
      mr,mg,mb,ma=P[AX-x,y]
      near=any(outside(x+dx,y+dy) for dx in(-1,0,1) for dy in(-1,0,1))
      if near and ma<250: D[x-X0,y-Y0]=(mr,mg,mb,ma); continue
    near=any(outside(x+dx,y+dy) for dx in(-1,0,1) for dy in(-1,0,1))
    if near and x<=98: D[x-X0,y-Y0]=(r,g,b,a); continue
    # inside the shield: lay it on white so the white parts are solid
    k=a/255; D[x-X0,y-Y0]=(round(r*k+255*(1-k)),round(g*k+255*(1-k)),round(b*k+255*(1-k)),255)
dst=dst.crop(dst.getbbox())
dst.save(ROOT+'/assets/crest.png',optimize=True)
print('size',dst.size)
