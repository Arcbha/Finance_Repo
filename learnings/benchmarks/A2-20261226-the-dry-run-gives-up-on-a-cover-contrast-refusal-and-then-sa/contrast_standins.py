"""how often the cover words are refused for a stand-in picture's own colours: the options stage alone, one stand-in after another, free.
TRIES=1 is main today; TRIES=4 is the patch"""
import sys; sys.path.insert(0,'engine')
import dry_run, rehearse, produce, itertools
S=sys.argv[1]; real=produce.stages_for; was=rehearse.Studio.__init__
produce.stages_for=lambda s:[x for x in real(s) if x.name=='options']
for tries in (1,4):
    dry_run.TRIES=tries; bad=0; N=int(sys.argv[2])
    for k in range(N):
        def init(self,*a,_k=k,**kw):
            was(self,*a,**kw); self.covers=self.covers[_k*3%len(self.covers):]+self.covers[:_k*3%len(self.covers)]
        rehearse.Studio.__init__=init
        rc,lines,sec=dry_run.run(S); hit=any('local contrast' in x for x in lines); bad+=hit
        print(tries,k,'refused for the stand-in' if hit else 'goes on',round(sec),flush=True)
    print('TRIES',tries,'ended there',bad,'of',N,flush=True)
