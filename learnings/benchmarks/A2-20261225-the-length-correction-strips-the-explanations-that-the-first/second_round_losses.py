"""What a slide loses between the writer's first answer and its correction. Run from the repo root. Actual saved DeepSeek answers, no paid call.
Loss = the first answer spelled out letters, gave a period or a named cause/definition that the correction no longer prints on that slide."""
import json,glob,re,collections
SPELT=re.compile(r"\(([A-Z]{2,6})s?\)|\b([A-Z]{2,6})s? \(")
PER=re.compile(r"(?i)\b(?:over|in|during|for) the (?:past|last|next) [\w-]+ (?:days?|weeks?|months?|quarters?|years?)|\b(?:last|this) (?:week|month|quarter|year)\b|\bas of [A-Z]\w+(?: \d+)?(?:, \d{4})?|\b(?:between|from) [A-Z]\w+ \d+ (?:and|to) [A-Z]\w+ \d+")
def text(a): 
    out=[]
    for k in('heading','dek','rows','items','bullets','copy'):
        v=a.get(k)
        for x in (v if isinstance(v,list) else [v] if v else []): out.append(' '.join(str(y) for y in x.values() if y) if isinstance(x,dict) else str(x))
    return ' '.join(out)
def body(a): return text({k:v for k,v in a.items() if k in('rows','items','bullets','copy')})
nb=lambda t:len(re.findall(r"[\w₹$%’'.,-]*\w[\w%’'.,-]*",t))
posts=slides=0;lost=collections.Counter();short=[]
for p in sorted(glob.glob('studio/carousels/*/.paid-calls.json')):
    runs=collections.defaultdict(list)
    for r in json.load(open(p)).values():
        if r.get('step')=='slides' and isinstance(r.get('reply'),list) and r['reply'] and isinstance(r['reply'][0],dict): runs[(r.get('req'),r.get('attempt'))].append((r['at'],r['reply'][0]))
    for run,A in runs.items():
        A.sort(key=lambda x:x[0])
        if len(A)<2: continue
        posts+=1; cur={n:dict(a) for n,a in A[0][1].items() if n.isdigit() and isinstance(a,dict)}
        for _,b in A[1:]:
            for n,x in b.items():
                if not(n.isdigit() and isinstance(x,dict) and n in cur): continue
                new={**cur[n],**x}
                if body(new)==body(cur[n]) and text(new)==text(cur[n]): continue
                slides+=1; o,w=text(cur[n]),text(new); L=[]
                a0={y for m in SPELT.findall(o) for y in m if y};a1={y for m in SPELT.findall(w) for y in m if y}
                gone=[z for z in a0-a1 if re.search(rf"\b{z}",w) or True]
                if gone: L.append('spelling of '+','.join(gone))
                pl={m.group(0).lower() for m in PER.finditer(o)}-{m.group(0).lower() for m in PER.finditer(w)}
                if pl and not PER.search(w): L.append('period: '+', '.join(pl))
                if L: lost['slides with a loss']+=1; print(p.split('/')[2],A[0][0][5:16],'slide',n,'|',nb(body(cur[n])),'->',nb(body(new)),'body words |','; '.join(L))
                short.append((nb(body(cur[n])),nb(body(new)))); cur[n]=new
print(posts,'builds with a correction;',slides,'slides changed;',dict(lost))
s=[(a,b) for a,b in short if a]; s.sort(); print('median body words before/after',sorted(a for a,b in s)[len(s)//2],sorted(b for a,b in s)[len(s)//2],'; slides cut by a third or more:',sum(b<=a*2/3 for a,b in s),'of',len(s))
