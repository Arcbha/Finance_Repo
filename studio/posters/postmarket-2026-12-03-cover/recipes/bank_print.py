"""Screenprint the Jhunir branch in spot inks and knock a descending cut through the plate."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

POSTER = Path(__file__).resolve().parents[1]
ASSETS = POSTER / "assets"
CAROUSEL = POSTER.parents[1] / "carousels" / POSTER.name.removesuffix("-cover")
S = 2
W, H = 1080 * S, 780 * S
photo = Image.open(ASSETS / "sbi-jhunir.jpg").convert("RGB")
source = Image.open(ASSETS / "cover-art-lanczos-x4.png").convert("RGB")
# Only the artist's printed field at the far right enters the revised art.
field = source.crop((1530, 10, 2080, 1550)).resize((W, H))
stock = Image.new("RGB", (W, H), "#8C1E11")
stock.paste(field)
photo = ImageOps.fit(photo, (W, 1220), centering=(0.50, 0.18))
lum = np.asarray(ImageOps.autocontrast(ImageOps.grayscale(photo), cutoff=1)).astype(float) / 255
yy, xx = np.indices(lum.shape)
screen = (np.cos((xx + yy * .36) * 2 * np.pi / 10) + np.cos((yy - xx * .36) * 2 * np.pi / 10)) * .5
value = np.clip(.05 + lum * .99 + screen * .095, 0, 1)
inks = np.array([[23,16,13],[140,30,17],[192,32,27],[241,240,233],[246,239,228]])
ramp = [0,.32,.49,.73,1]
printed = Image.fromarray(np.stack([np.interp(value,ramp,ch) for ch in inks.T],axis=-1).astype('uint8'))
# A strip of paper carries the photographed storefront. Its lower cut is the same gesture as the sell-off.
top = 130 * S
stock.paste(printed,(0,top))
mask = Image.new("L",(W,H))
draw = ImageDraw.Draw(mask)
def polygon(points):
    draw.polygon([(x*S,y*S) for x,y in points], fill=255)
polygon([(405,310),(570,379),(637,340),(874,465),(897,414),(977,607),(767,601),(806,554),(632,452),(569,484),(393,385)])
# Use the actual red ink bank from the source in the opening, with a narrow unprinted register at its edge.
from PIL import ImageFilter
rim = mask.filter(ImageFilter.MaxFilter(15))
stock.paste(Image.new('RGB',(W,H),'#F1F0E9'), mask=rim)
stock.paste(field,mask=mask)
# Crop the art's lower margin into ink, keeping all of the headline on deep vermilion.
rng=np.random.default_rng(69)
edge_noise=np.interp(np.arange(W),np.arange(0,W+4,4),rng.normal(0,1.8,len(np.arange(0,W+4,4))))
upper=131*S+np.sin(np.arange(W)*.010)*4+edge_noise
lower=723*S+np.arange(W)*.029+np.sin(np.arange(W)*.012)*7+edge_noise
yy=np.arange(H)[:,None]
outside=(yy<upper)|(yy>lower)
pixels=np.asarray(stock).copy()
pixels[yy<upper]=np.asarray(field)[yy<upper]
pixels[yy>lower]=[140,30,17]
Image.fromarray(pixels).save(ASSETS/'branch-print.jpg',quality=96,subsampling=0)
# A narrow proof cut lifts the actual SBI frontage back into the policy explanation.
echo=printed.crop((10,0,940,543))
ew,eh=echo.size
mask=Image.new('L',echo.size)
ed=ImageDraw.Draw(mask)
ed.polygon([(0,0),(ew,0),(ew,eh),(int(.80*ew),int(.75*eh)),(int(.53*ew),int(.81*eh)),(0,int(.52*eh))],fill=255)
echo.putalpha(mask)
echo.save(CAROUSEL/'build/assets/branch-proof.png')
