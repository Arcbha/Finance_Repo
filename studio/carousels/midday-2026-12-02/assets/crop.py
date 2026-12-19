from PIL import Image
D = 'studio/carousels/midday-2026-12-02/assets/'
W = Image.new('RGBA', (2400, 800), (251, 229, 146, 255))
for i, k in enumerate(['kitchen', 'bedroom', 'house']):
    im = Image.open(D + k + '-raw.png').convert('RGBA')
    bb = im.getbbox()
    print(k, bb)
    c = im.crop(bb)
    c.save(D + k + '.png')
    c.thumbnail((780, 780))
    W.alpha_composite(c, (i * 800, 0))
W.convert('RGB').save(D + 'preview.jpg')
