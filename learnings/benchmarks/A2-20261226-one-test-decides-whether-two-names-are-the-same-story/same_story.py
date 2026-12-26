import sys,json,re,glob,os; sys.path.insert(0,'engine')
import carousel, sameness, motif, follow, post_cost, post_budget, edition_plan
ns=sorted(os.path.basename(x) for x in glob.glob('studio/carousels/*') if os.path.isfile(x+'/carousel.json'))
reg=json.loads(carousel.PALETTE_REG.read_text()); out={}
for n in ns:
    o={}
    o['before']=carousel.before(n,reg)[-5:]; o['recent']=sameness.recent(n,5); o['motif']=[p['slug'] for p in motif.previous(n)]
    o['follow']=sorted(h[0] for h in follow.history(n)); o['fonts']=sorted({w for w,_ in carousel.font_history(n) if not w.startswith('reel')})
    o['spent']=round(post_budget.past(n),4)
    c=post_cost.cost(n); o['cost']=[len(c['runs']),round(post_cost.dollars(c['total']),3),sum(v['tokens'] for k,v in c['total'].items() if k in('deepseek','claude','codex')),c['finished']]
    out[n]=o
f=post_cost.per_finished(); out['_finished']={k:v for k,v in f.items() if k!='posts'}; out['_posts']={r['slug']:[r['runs'],r['outcome'],round(post_cost.dollars(r['production']),3)] for r in f['posts']}
json.dump(out,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
