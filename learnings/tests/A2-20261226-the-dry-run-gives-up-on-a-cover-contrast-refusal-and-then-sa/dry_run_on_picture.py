import sys,os,itertools;sys.path.insert(0,'engine');os.environ['REQ']='dry-run'
import dry_run,rehearse
dry_run.TRIES=int(sys.argv[2])
class S(rehearse.Studio):
    def __init__(self,*a,**k): super().__init__(*a,**k); self.count=itertools.count(int(sys.argv[3]))
rehearse.Studio=S
print(sys.argv[1:],dry_run.run(sys.argv[1]),'STOPS',dry_run.STOPS)
