import sys,re; sys.path.insert(0,'/home/user/trial/engine')
import story_line as L
from test_story_line import RATIO
p=RATIO.split('\n\n'); REV=p[0]+'\n\n'+' '.join(reversed(re.split(r'(?<=[.])\s+',p[-1])))
T=[(0,"Private insurers' claims exceeded premium in FY26."),(0,"Private insurers' claims exceeded premium in FY22."),(1,"State-run insurers' claims exceeded premium in FY26."),(0,"State-run insurers' claims exceeded premium in FY22."),
(0,"Insurers' motor claims exceeded premium in FY26."),(1,"Private insurers' claims stayed below premium in FY26."),(0,"State-run insurers' claims stayed below premium in FY26."),(1,"State-run insurers' claims exceeded premium in FY26, while private insurers stayed below premium in FY26."),(0,"State-run insurers' claims stayed below premium in FY26, while private insurers exceeded premium in FY26."),
(0,"Private insurers' claims exceeded premium."),(0,"State-run insurers' claims ratio fell between FY22 and FY26."),(1,"State-run insurers' claims ratio rose between FY22 and FY26."),(0,"Private insurers' claims ratio rose between FY22 and FY26.")]
if __name__=="__main__":
  for name,src in (("in order",RATIO),("reversed",REV)):
    print(name, L.by_group(L.sentences([src]),L.PAIRS[0]))
    for ok,x in T:
      r=[w for _,w in L.misread({'slides':[{'type':'cover','title':'x'},{'heading':'H','dek':x}]},[src])]
      print('OK ' if (not r)==bool(ok) else 'BAD','held  ' if r else 'passes',x,'|',(r or [''])[0][-120:])
