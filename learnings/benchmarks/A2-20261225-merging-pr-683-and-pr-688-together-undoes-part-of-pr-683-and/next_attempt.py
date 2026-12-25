"""What the next attempt on evening-2026-12-21-v5 would do with the two plan answers already paid for. Every provider call is blocked."""
import sys,json,shutil,os
sys.path.insert(0,'engine')
import editorial_coordinator as ec
from pathlib import Path
s=sys.argv[1]; d=Path('studio/carousels')/s; keep=os.path.abspath('.')+'-k'
ec.record=lambda *a,**k:None
def no(*a,**k): raise SystemExit('RESULT: a new Sol call would be bought')
ec.call=no; ec.via_role_server=no
shutil.copytree(d,keep,dirs_exist_ok=True)
try:
    plan,pr,calls,_=ec.plan_post(s); print('RESULT: no call; calls',calls,'problems',pr)
except SystemExit as e: print(e)
finally: shutil.rmtree(d); shutil.move(keep,d)
