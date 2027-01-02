"""Original procedural TRI Calendar art, selected by Vietnam calendar date.
No external image assets, network, AI calls, or additional dependencies.
"""
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops


@dataclass(frozen=True)
class Theme:
    title: str
    motif: str
    colors: tuple


# Inky base, pigment, secondary pigment, luminous accent.
PALETTES = {
    "winter": ("0b1425", "293e5c", "668bab", "b7d4df"),
    "spring": ("17271c", "506d4c", "9cbd7f", "e0dd9b"),
    "summer": ("0c2733", "17687b", "77bbaa", "c9e1a8"),
    "autumn": ("281b20", "813e32", "c4774a", "edbf82"),
    "gold": ("211b25", "74452c", "bd8245", "f3d7a1"),
    "red": ("271321", "8b2838", "d35b52", "f6c086"),
    "rose": ("2c1b34", "8c526e", "cb809d", "f6bbbf"),
    "forest": ("0d251f", "28664d", "7ab080", "d8dba1"),
    "ocean": ("0c1e37", "215383", "39a1bb", "a4e3e0"),
    "violet": ("20172f", "5b487e", "9a81c4", "e7cbe9"),
    "paper": ("20242b", "555961", "b3a89a", "e9d8c0"),
    "space": ("101426", "45426a", "9b79a9", "e7bb9e"),
    "christmas": ("10241e", "305840", "a93d42", "e5c482"),
    "moon": ("151c35", "354a79", "858bb8", "f4d9aa"),
    "flag": ("301a21", "962c3c", "ce6b45", "f9d17a"),
}


def theme(title, motif, palette):
    return Theme(title, motif, tuple(tuple(bytes.fromhex(c)) for c in PALETTES[palette]))


# Not a public holiday database: selected cultural/creative/UN observances.
# Fixed dates recur annually. Variable dates are explicitly handled below.
FIXED = {
    (1, 1): theme("New Year's Day", "sparks", "gold"),
    (1, 24): theme("International Day of Education", "folds", "paper"),
    (2, 2): theme("World Wetlands Day", "water", "forest"),
    (2, 14): theme("Valentine's Day", "bloom", "rose"),
    (2, 21): theme("International Mother Language Day", "ribbon", "violet"),
    (3, 3): theme("World Wildlife Day", "bloom", "forest"),
    (3, 8): theme("International Women's Day", "bloom", "rose"),
    (3, 20): theme("International Day of Happiness", "orbit", "gold"),
    (3, 21): theme("World Poetry Day", "ribbon", "violet"),
    (3, 22): theme("World Water Day", "water", "ocean"),
    (4, 7): theme("World Health Day", "orbit", "forest"),
    (4, 12): theme("International Day of Human Space Flight", "orbit", "space"),
    (4, 15): theme("World Art Day", "ribbon", "rose"),
    (4, 22): theme("Earth Day", "planet", "forest"),
    (4, 23): theme("World Book Day", "folds", "paper"),
    (4, 27): theme("International Design Day", "folds", "violet"),
    (4, 30): theme("Reunification Day — Vietnam", "sparks", "flag"),
    (5, 1): theme("International Workers' Day", "folds", "red"),
    (5, 22): theme("International Day for Biological Diversity", "bloom", "forest"),
    (6, 3): theme("World Bicycle Day", "orbit", "summer"),
    (6, 5): theme("World Environment Day", "planet", "forest"),
    (6, 8): theme("World Oceans Day", "water", "ocean"),
    (6, 21): theme("International Day of Yoga", "orbit", "summer"),
    (7, 20): theme("International Moon Day", "planet", "moon"),
    (8, 9): theme("International Day of the World's Indigenous Peoples", "ribbon", "autumn"),
    (8, 12): theme("International Youth Day", "sparks", "summer"),
    (8, 19): theme("World Humanitarian Day", "ribbon", "gold"),
    (9, 2): theme("National Day — Vietnam", "sparks", "flag"),
    (9, 8): theme("International Literacy Day", "folds", "paper"),
    (9, 21): theme("International Day of Peace", "bloom", "winter"),
    (9, 27): theme("World Tourism Day", "planet", "summer"),
    (10, 5): theme("World Teachers' Day", "folds", "gold"),
    (10, 10): theme("World Mental Health Day", "orbit", "violet"),
    (10, 20): theme("Vietnamese Women's Day", "bloom", "rose"),
    (10, 31): theme("Halloween", "planet", "autumn"),
    (11, 10): theme("World Science Day", "orbit", "space"),
    (11, 20): theme("Vietnamese Teachers' Day", "folds", "gold"),
    (12, 10): theme("Human Rights Day", "ribbon", "winter"),
    (12, 11): theme("International Mountain Day", "folds", "winter"),
    (12, 24): theme("Christmas Eve", "tree", "christmas"),
    (12, 25): theme("Christmas Day", "tree", "christmas"),
    (12, 31): theme("New Year's Eve", "sparks", "gold"),
}
# Vietnam lunar calendar, checked 2026–2032; do not guess beyond table.
TET = {2026:(2,17), 2027:(2,6), 2028:(1,26), 2029:(2,13),
       2030:(2,2), 2031:(1,23), 2032:(2,11)}
MID_AUTUMN = {2026:(9,25), 2027:(9,15), 2028:(10,3), 2029:(9,22),
              2030:(9,12), 2031:(10,1), 2032:(9,19)}
SEASONS = {
    "winter": theme("Winter", "folds", "winter"),
    "spring": theme("Spring", "bloom", "spring"),
    "summer": theme("Summer", "water", "summer"),
    "autumn": theme("Autumn", "ribbon", "autumn"),
}


def select_theme(day):
    # Vietnam festival windows are design windows, not official days off.
    if day.year in TET:
        start = date(day.year, *TET[day.year])
        if -2 <= (day-start).days <= 4:
            return theme("Tet — Lunar New Year", "bloom", "red"), True
    if day.year in MID_AUTUMN:
        start = date(day.year, *MID_AUTUMN[day.year])
        if -1 <= (day-start).days <= 1:
            return theme("Mid-Autumn Festival", "planet", "moon"), True
    # First Monday in October; architecture wins a collision with Teachers' Day.
    if day.month == 10 and day.day <= 7 and day.weekday() == 0:
        return theme("World Architecture Day", "folds", "paper"), True
    if (day.month, day.day) in FIXED:
        return FIXED[day.month, day.day], True
    season = ("winter" if day.month in (12,1,2) else "spring" if day.month in (3,4,5)
              else "summer" if day.month in (6,7,8) else "autumn")
    seasonal = SEASONS[season]
    # A rotating collection, always using the existing seasonal palette.
    motifs = ("folds", "planet", "orbit", "ribbon", "bloom", "water")
    offset = motifs.index(seasonal.motif)
    motif = motifs[(day.toordinal() + offset) % len(motifs)]
    return Theme(seasonal.title, motif, seasonal.colors), False


def mix(a, b, t):
    return tuple(round(x + (y-x)*t) for x,y in zip(a,b))


@lru_cache(maxsize=32768)
def luminance(rgb):
    def linear(v):
        v /= 255
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return sum(w*linear(v) for w,v in zip((.2126,.7152,.0722),rgb[:3]))


def contrast(a,b):
    lo,hi=sorted((luminance(a),luminance(b)))
    return (hi+.05)/(lo+.05)


def render_background(day, size=(1170,2532)):
    """Draw original artwork at half resolution, then apply a legibility mask."""
    t, is_event = select_theme(day)
    base, pigment, secondary, accent = t.colors
    w,h=585,1266
    # Events keep their exact original seed; ordinary art varies by local date.
    seed = f"{t.title}:{day.month}:{day.day}" if is_event else f"{t.title}:{day.isoformat()}"
    rng=random.Random(seed)
    gradient=Image.new("RGB",(1,h))
    gradient.putdata([mix(base,mix(base,pigment,.68),.5-.5*math.cos(math.tau*y/h)) for y in range(h)])
    backdrop=gradient.resize((w,h))
    art=Image.new("RGBA",(w,h))
    draw=ImageDraw.Draw(art,"RGBA")
    cx,cy=355+rng.randint(-30,30),290+rng.randint(-12,15)

    def ellipse(x,y,rx,ry,col,alpha=255):
        draw.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(*col,alpha))

    if t.motif=="planet":
        r=186
        # Sculptural sphere with hand-rendered lighting.
        for i in range(r,0,-1):
            u=1-i/r
            ellipse(cx-u*44,cy-u*55,i,i,mix(pigment,accent,u**.55))
        for k in range(15):
            y=cy-r+22+k*23
            dx=math.sqrt(max(0,r*r-(y-cy)**2))
            draw.arc((cx-dx,y-18,cx+dx,y+18),0,180,fill=(*secondary,100),width=2)
        draw.ellipse((cx-r-25,cy-r-25,cx+r+25,cy+r+25),outline=(*accent,105),width=2)
    elif t.motif=="tree":
        # Folded, sculptural evergreen, not a literal stock illustration.
        for k in range(6):
            y=cy-165+k*59; spread=44+k*31
            draw.polygon([(cx,y-35),(cx-spread,y+70),(cx+spread,y+70)],fill=(*mix(pigment,secondary,k/6*.6),255))
            draw.polygon([(cx,y-35),(cx,y+65),(cx+spread,y+70)],fill=(*mix(pigment,base,.42),255))
            draw.line([(cx-spread,y+70),(cx,y+65),(cx+spread,y+70)],fill=(*accent,135),width=2)
        for k in range(26):
            y=cy-92+rng.random()*340; spread=(y-cy+180)*.47
            x=cx+rng.uniform(-spread,spread)
            ellipse(x,y,2.2,2.2,accent,210)
        ellipse(cx,cy-203,6,6,accent)
    elif t.motif=="folds":
        # Architectural folded slabs with distinct lit faces.
        for k in range(9):
            x=cx-215+k*41; y=cy+105-k*26; ht=160+((k*43)%105)
            a=mix(pigment,accent,k/9)
            draw.polygon([(x,y),(x+85,y-38),(x+85,y-ht-38),(x,y-ht)],fill=(*a,255))
            draw.polygon([(x+85,y-38),(x+124,y-12),(x+124,y-ht-12),(x+85,y-ht-38)],fill=(*mix(a,base,.59),255))
            draw.polygon([(x,y-ht),(x+85,y-ht-38),(x+124,y-ht-12),(x+39,y-ht+26)],fill=(*mix(a,accent,.53),255))
    elif t.motif=="bloom":
        # Layered botanical sculpture with petal-shaped gradient ribbons.
        for layer in range(3):
            n=8+layer*3
            for k in range(n):
                a=math.tau*k/n+layer*.27
                length=194-layer*42
                pts=[]
                for j in range(81):
                    u=j/80*math.tau
                    rad=length*(.48+.48*math.cos(u))
                    side=math.sin(u)*(49-layer*8)
                    pts.append((cx+rad*math.cos(a)-side*math.sin(a),cy+rad*math.sin(a)+side*math.cos(a)))
                col=mix(pigment,accent,(layer+1)/4 + (k%3)*.055)
                draw.polygon(pts,fill=(*col,235))
                draw.line(pts[:41],fill=(*mix(col,accent,.65),180),width=2)
        ellipse(cx,cy,20,20,accent)
        for i in range(20):
            a=i*2.399; r=3*math.sqrt(i)
            ellipse(cx+r*math.cos(a),cy+r*math.sin(a),1.7,1.7,base,230)
    elif t.motif=="sparks":
        for k in range(55):
            a=rng.random()*math.tau; r=rng.uniform(35,210)
            length=rng.uniform(10,64)
            x,y=cx+r*math.cos(a),cy+r*math.sin(a)
            col=mix(secondary,accent,rng.random())
            draw.line((x,y,x+length*math.cos(a),y+length*math.sin(a)),fill=(*col,200),width=rng.randint(1,4))
            ellipse(x,y,2,2,accent,180)
        for k in range(4):
            r=32+k*19
            draw.arc((cx-r,cy-r,cx+r,cy+r),25+k*17,240+k*20,fill=(*accent,150),width=2)
    elif t.motif=="orbit":
        for k in range(17):
            r=52+k*10
            box=(cx-r,cy-r*.62,cx+r,cy+r*.62)
            draw.arc(box,25+k*12,330+k*12,fill=(*mix(pigment,accent,k/16),220),width=5)
        for a,r in ((1.3,170),(3.7,135),(5.8,88)):
            ellipse(cx+r*math.cos(a),cy+r*.62*math.sin(a),13,13,accent)
    else:
        # Long flowing silk/paper bands: an original abstract landscape.
        for k in range(14):
            pts=[]
            for j in range(90):
                x=-65+j*8
                y=cy-15+k*11+85*math.sin(j/20+k*.19)+35*math.cos(j/10+k*.11)
                if t.motif=="water": y+=44*math.sin(j/11)
                pts.append((x,y))
            col=mix(pigment,accent,k/14)
            draw.line(pts,fill=(*col,235),width=15)
            draw.line([(x,y-5) for x,y in pts],fill=(*mix(col,accent,.48),180),width=1)

    # Vary the ordinary silhouette without changing event artwork or the UI.
    if not is_event:
        if rng.randrange(2):
            art = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            cx = w - 1 - cx
        art = art.rotate(rng.choice((-16, -9, 0, 9, 16)),
                         resample=Image.Resampling.BICUBIC, center=(cx, cy))
        draw = ImageDraw.Draw(art, "RGBA")

    # A second, quieter visual echo near the bottom edge.
    for k in range(9):
        x=-160+k*24
        draw.arc((x,1015-k*4,x+920,1510+k*12),194,345,
                 fill=(*mix(pigment,secondary,k/12),72),width=2)
    # Ambient blurred light behind forms, subtle material grain across all art.
    glow=art.filter(ImageFilter.GaussianBlur(34))
    backdrop=Image.alpha_composite(backdrop.convert("RGBA"),glow)
    backdrop=Image.alpha_composite(backdrop,art)
    # Keep top clock and entire existing calendar area dark and readable.
    # Art is visible as a single composition, not as a separate UI panel.
    mask=Image.new("L",(1,h))
    def smooth(t):
        t=max(0,min(1,t)); return t*t*(3-2*t)
    def strength(y):
        upper=smooth((y-65)/165)
        body=smooth((y-315)/230)
        lower=smooth((y-1090)/150)
        return round(255*(.28+.72*upper)*(1-.92*body+.35*lower))
    mask.putdata([strength(y) for y in range(h)])
    out=Image.composite(backdrop,Image.new("RGBA",(w,h),(*base,255)),mask.resize((w,h)))
    # A second soft veil protects the calendar area (never a hard panel).
    veil=Image.new("L",(1,h))
    veil.putdata([round(235*smooth((y-285)/145)*(1-.70*smooth((y-1100)/145))) for y in range(h)])
    out=Image.composite(Image.new("RGBA",(w,h),(*base,255)),out,veil.resize((w,h)))
    # A low-amplitude grain, generated from the same seed.
    grain=Image.new("L",(w,h))
    grain.putdata([128+rng.randint(-5,5) for _ in range(w*h)])
    rgb=Image.merge("RGB",tuple(ImageChops.add(ch,grain,offset=-128) for ch in out.convert("RGB").split()))
    return rgb.resize(size,Image.Resampling.LANCZOS).convert("RGBA"),t,is_event


def choose_ink(img, box, preferred, alternatives, minimum=4.5):
    # Sample the actual unpainted backdrop beneath a glyph (including extrema).
    x0,y0,x1,y1=map(int,box)
    crop=img.crop((max(0,x0),max(0,y0),min(img.width,x1+1),min(img.height,y1+1))).convert("RGB")
    samples=set(crop.getdata())
    candidates=[preferred,*alternatives]
    for col in candidates:
        if min(contrast(col,bg) for bg in samples)>=minimum:
            return (*col,255)
    return (*max(candidates,key=lambda col:min(contrast(col,bg) for bg in samples)),255)
