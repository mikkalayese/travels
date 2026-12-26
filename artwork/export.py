"""Export site images: magnets, die-cut stickers, map, stamp mask, starter photos."""
import os, sys
from PIL import Image, ImageFilter, ImageOps
from photostamps import load, paper
OUT = '/home/user/travels/public/'
def pad(i, p): o = Image.new('RGBA', (i.width+2*p, i.height+2*p)); o.paste(i, (p, p)); return o
def country(src, slug):
    m = Image.open(src).convert('RGBA'); m = m.crop(m.getchannel('A').getbbox()); m.thumbnail((760, 760), Image.LANCZOS)
    s = m.copy(); s.thumbnail((420, 420), Image.LANCZOS); s.save(f'{OUT}magnets/{slug}.webp', quality=88)
    q = pad(m, 30); a = q.getchannel('A').point(lambda v: 255 if v > 90 else 0)
    g = a.resize((a.width//2, a.height//2)).filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v-108)*7))).resize(a.size, Image.LANCZOS)
    st = Image.new('RGBA', q.size, (255, 253, 247, 0)); st.putalpha(g); st.alpha_composite(q); st.save(f'{OUT}stickers/{slug}.webp', quality=86)
slug = {'dominican': 'dominican-republic', 'korea': 'south-korea', 'hongkong': 'hong-kong'}
for f in sorted(os.listdir('final')): n = f[:-4]; country('final/'+f, slug.get(n, n))
country('spain.png', 'spain')
if 'all' in sys.argv:
    Image.open('map.png').convert('RGB').save(OUT+'img/map.webp', quality=80)
    m = Image.new('RGBA', paper().size, (0, 0, 0, 0)); m.putalpha(paper()); m.save(OUT+'img/stamp-mask.png')
