"""The saved cover option c: the gate as it is, then with ONE 256 px screen tile of the first picture left without its words. usage: undrawn_tile.py <engine copy with the post's poster folder>"""
import sys,asyncio,json; from pathlib import Path
E=Path(sys.argv[1]); sys.path.insert(0,str(E/'engine'))
import poster, editorial; from PIL import Image
d=poster.ROOT/'studio/posters/evening-2026-12-24-v4-cover'; spec={**json.loads((d/'poster.json').read_text()),'html':'concepts/c.html','scale':1}
out=Path('/tmp/undrawn.png'); tile=None; real=editorial.inspect_cover
async def with_tile(page,m,final,scale):
    if tile:
        im=Image.open(final).convert('RGB'); st=await page.add_style_tag(content='[data-t],[data-t] *{-webkit-text-fill-color:transparent!important}')
        await page.screenshot(path='/tmp/nowords.png'); await st.evaluate('e=>e.remove()')
        b=(*tile,tile[0]+256,tile[1]+256); im.paste(Image.open('/tmp/nowords.png').convert('RGB').crop(b),b[:2]); im.save(final)
    return await real(page,m,final,scale)
editorial.inspect_cover=with_tile
print('as saved:',asyncio.run(poster.shoot(d,spec,out))['readerIssues'])
for y in range(0,1350,256):
    for x in range(0,1080,256):
        tile=(x,y); r=asyncio.run(poster.shoot(d,spec,out))['readerIssues']
        if r: print(tile,len(r),[i.split('‘')[-1].split('’')[0] for i in r])
