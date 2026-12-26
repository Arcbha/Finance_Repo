"""free loop of saved covers with poster.py's own measures; no clip bought, nothing written into the repository"""
import sys,json,tempfile;sys.path.insert(0,'engine')
import soft_motion as s, poster, cv2, numpy as np
from pathlib import Path
def judge(cover,stiff=True,show=None):
    d=Path('studio/posters')/cover; m=json.load(open(d/'poster.json')).get('motion') or {}
    img=cv2.imread(str(d/'loop-plate.png')); full=cv2.imread(str(d/'poster.png'))
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); out=t/'x.mp4'; made=s.make(d/"loop-plate.png",m.get("action"),out)
        if not made.get('action'): return made['why']
        st={}; html=(d/'poster.html').read_text(); import re
        bare=not re.search(r'class="(?:hl|dk)"[^>]*background:',html)
        (t/'f').mkdir(); n,d0,seam,under=poster.composite_clip(out,d/'poster.png',d/'loop-plate.png',t/'f',1080,1350,made['seconds'],25,mode='whole',stats=st,bare=bare,action=made['action'])
        fs=[cv2.imread(str(x)) for x in sorted((t/'f').glob('*.png'))]
        small=[cv2.resize(f,(216,270),interpolation=cv2.INTER_AREA) for f in fs]; grey=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in small]
        pk,mn=poster.loop_motion(small); al=poster.loop_alive(grey); rw=poster.loop_rect_window(grey)[0]; sl=poster.loop_band_slide(grey)
        crossed=bare and (st['cross']>poster.CROSS_MAX or st['line']>poster.LINE_MAX)
        ok=dict(moves=pk>=poster.LOOP_PEAK and mn>=poster.LOOP_MEAN,alive=al>=poster.LOOP_ALIVE,zoom=not poster.loop_is_push_in(grey),window=rw<.92,slide=not(sl[0]>=.35 and abs(sl[2])+abs(sl[3])>=4),plate=d0<=9,seam=seam<=poster.SEAM_MAX,clear=under<=poster.TYPE_OVER_MOTION and not crossed)
        if show:
            cv2.imwrite(show+'.jpg',np.hstack([cv2.resize(fs[i],(432,540),interpolation=cv2.INTER_AREA) for i in (0,12,25,38,50,62)]))
            import subprocess; subprocess.run(['ffmpeg','-v','error','-y','-framerate','25','-i',str(t/'f'/'f%04d.png'),'-vf','format=yuv420p','-crf','17',show+'.mp4'],check=True)
        return made['action'],made['bend'],f"peak {pk:.3f} mean {mn:.3f} alive {al:.2f} under {under:.2f} line {st['line']:.2f} seam {seam:.2f}",[k for k,v in ok.items() if not v] or 'PASS'
if __name__=='__main__':
    for c in sys.argv[1:]: print(c,judge(c+'-cover',True,'/tmp/w/free-'+c))
