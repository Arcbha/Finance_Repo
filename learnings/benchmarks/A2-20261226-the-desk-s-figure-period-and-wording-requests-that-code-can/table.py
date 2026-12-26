"""looks.json (the saved looks bought after a desk request) + hand labels -> looks.md. Labels: figure period meaning name term repeat broken cause picture wording"""
import json,sys,collections
L=json.load(open(sys.argv[1]))
#  index: (kinds, found by) found: new / today / no
H={1:('cause, term, wording','no'),2:('wording','no'),3:('picture, cause, repeat','no'),4:('meaning (EBITDA)','new'),5:('wording, repeat','no'),6:('wording','no'),7:('repeat, name','no'),
8:('term, broken, repeat','no'),9:('cause, term, wording','no'),10:('picture','no'),11:('picture','no'),12:('repeat, wording, picture','no'),13:('name, picture','no'),14:('meaning (first), wording','new'),
17:('name, wording','no'),18:('wording, cause','today'),19:('wording, period','no'),20:('wording','no'),21:('figure, period, name','today'),22:('name, period, cause','no'),23:('broken','new'),24:('repeat','no'),
25:('meaning, wording, cause','no'),26:('wording, picture','no'),27:('picture','no'),28:('meaning','no'),29:('repeat, name, picture','no'),30:('period (background only)','new'),31:('meaning, wording','no'),32:('broken','no'),
33:('name, wording, cause','no'),34:('figure (year standing only in background)','reconstructed'),35:('wording, term, name, cause','no'),37:('name, term, meaning (people)','new'),38:('wording','today'),39:('wording, term','no'),40:('cause, term','no'),41:('picture, wording','no')}
print('| Post | Look bought (UTC, Dec) | Tokens | The desk asked | Kind | Slide words as they stood saved | Found free |\n|---|---|---|---|---|---|---|')
c=collections.Counter();t=collections.Counter();k=collections.Counter();s=0
for i,x in enumerate(L):
    if i not in H: continue
    a,f=H[i];c[f]+=1;t[f]+=x['tokens'];ok=bool(x.get('state')) and i!=34;s+=ok   # 34: the saved words are the corrected ones
    for y in {z.split(' (')[0].strip() for z in a.split(',')}:k[y]+=1
    print(f"| {x['slug']} | {x['bought'][8:16].replace('T',' ')} | {x['tokens']:,} | {' '.join(str(q)[6:] for q in x['desk'])} | {a} | {'yes' if ok else 'no'} | {f} |")
print('\nlooks',sum(c.values()),'tokens',sum(t.values()),dict(c),dict(t),'words saved',s,'kinds',dict(k.most_common()))
