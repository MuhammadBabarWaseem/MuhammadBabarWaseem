# Inline subset copies of the site's fonts (Schibsted Grotesk, JetBrains Mono) into each SVG, so GitHub shows the real type.
# Run: python build.py (needs fonttools + brotli). Reads src/*.svg, writes img/*.svg
import base64, glob, io, os, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont
MEDIA = 'fonts'  # both fonts are SIL Open Font License
FONTS = {'SG': 'SchibstedGrotesk.woff2', 'JB': 'JetBrainsMono.woff2'}
os.makedirs('img', exist_ok=True)

def face(name, text):
    f = TTFont(os.path.join(MEDIA, FONTS[name]))
    s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    s.populate(text=text); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:100 900}" % (name, base64.b64encode(b.getvalue()).decode())

for src in sorted(glob.glob('src/*.svg')):
    svg = open(src).read()
    text = ''.join(re.findall(r'>([^<>]+)<', re.sub(r'<style>.*?</style>', '', svg, flags=re.S))) + ' '
    used = [n for n in FONTS if f"'{n}'" in svg]
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in used))
    out = 'img/' + os.path.basename(src)
    open(out, 'w').write(svg)
    print(out, round(len(svg) / 1024), 'KB')

avatar = "img/profile-avatar.svg"
png = "img/profile-avatar.png"
if os.path.isfile(avatar):
    try:
        import cairosvg

        cairosvg.svg2png(url=avatar, write_to=png, output_width=512, output_height=512)
        print(png, round(os.path.getsize(png) / 1024), "KB")
    except ImportError:
        print("skip PNG avatar (pip install cairosvg)", file=sys.stderr)
