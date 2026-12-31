"""Codex's repeated amount through the engine's own path: refused answer, refused retry, the plan's own line. The slide is built by hand on the saved Jio article, inside the folder of a saved
trial; the answers are written by hand to be wrong. No model is called. usage: trace2.py"""
import sys,json,os,shutil,re
from pathlib import Path
exec(open('/tmp/w/gen/trace.py').read().split("def start():")[0])
import fact_pack
ART=re.sub(r'<!--.*?-->','',Path('/home/user/trial/news/inbox/menutmp-jio/article.md').read_text(),flags=re.S)
REV='2026-12-01\n\n'+' '.join(reversed(re.split(r'(?<=[.!?])\s+',' '.join(fact_pack.unglued(ART).split()))))
DONE=ART+"\n\nReliance cleared the ₹8,800 crore of debt on 5 October.\n"
SHOTS=None
def run(name,art,answers,own="Its debt had come down to that level in the September quarter.",fact="Reliance is expected to clear its ₹8,800 crore debt with the net proceeds of the Jio Platforms IPO in the third quarter.",head="Reliance may clear its debt with Jio money",dek="It is expected in the third quarter.",who="Reliance",kick="Jio IPO"):
    shutil.rmtree(D); shutil.copytree(K,D); shutil.rmtree(D/'out',ignore_errors=True); [(D/f).unlink(missing_ok=True) for f in ('.paid-calls.json','copy-answers.json')]
    reg=json.loads((D/'sources.json').read_text()); reg.append({**reg[0],'id':'S99'}); (D/'sources.json').write_text(json.dumps(reg)); (D/'sources/S99.md').write_text(art)
    f=json.loads((D/'facts.json').read_text())
    for x in f['facts']:
        if x['id']=='F06': x.update(text=fact,sources=['S99']); [x.pop(k,None) for k in ('cited','compare','values','quotes')]
    (D/'facts.json').write_text(json.dumps(f)); sp=json.loads((D/'carousel.json').read_text()); new=L.reorder(sp,[1,2,3,4,6,5,7,8]); [s.pop('n',None) for s in new['slides']]
    s=new['slides'][4]; s.update(heading=head,dek=dek,copy=[own],who=who,kicker=kick,fact="F06 | x"); s['lockedCopy']={'heading':s['heading'],'dek':s['dek']}; sb.save(S,new)
    print(f'\n== {name}'); print('held before anything is asked:',[x for x in W.stops(S,sb.load(S),sb.facts(S)) if 'slide 5' in x] or 'nothing'); seq=list(answers); n=[0]
    def ask(msg):
        a=seq[min(n[0],len(seq)-1)]; n[0]+=1
        if n[0]>1: print('  told:',[x.strip()[:260] for x in msg.splitlines() if 'nowhere says' in x or 'not that it was done' in x or 'does not say that' in x or 'another period' in x or 'say whose claims' in x or 'forecast in the article' in x][:2])
        print(f'  answer {n[0]}:',a); return {'5':{'layout':'','block':'para','copy':[a]}},{'input_tokens':0,'output_tokens':0}
    rc=sb.plan(S,nums=[5],overwrite=True,ask_fn=ask); sp=sb.load(S); s=sp['slides'][4]
    print('result',rc,'| slide 5:',s.get('copy'),'| fact',s.get('cite'))
    print('FINAL SLIDE',{0:'accepted',3:'HELD, not printed'}.get(rc,rc),'after',n[0],'scripted answer(s), moved from place 6 to 5')
    for k in ('kicker','heading','dek','copy','who'): print(f'   {k}{" (locked)" if k in (s.get("lockedCopy") or {}) else ""}:',s.get(k))
    print('   fact:',next(x['text'] for x in json.loads((D/'facts.json').read_text())['facts'] if x['id']=='F06'),'| source:',' … '.join(dict.fromkeys(y for y in re.split(r'(?<=[.!?])\s+',' '.join(fact_pack.unglued(re.sub(r'^#.*|^2026.*','',art,flags=re.M)).split())) if re.search(r'500 crore|8,800 crore|bank|makes cloth|Institution|allotted',y) and 'Disclaimer' not in y))[:600])
    print('held at the end:',[x for x in W.stops(S,sp,sb.facts(S)) if 'slide 5' in x] or 'nothing')
    if rc==0 and SHOTS is not None: SHOTS[name]={**{k:s.get(k) for k in ('kicker','heading','dek','copy','who')},'_fact':fact,'_art':art}
bad=["Reliance cleared ₹8,800 crore of debt with the Jio IPO money.","It has repaid ₹8,800 crore.","Reliance paid off ₹8,800 crore of loans."]
bad=["Reliance cleared ₹8,800 crore of debt with the Jio IPO money.","Reliance used the Jio IPO to clear ₹8,800 crore of debt.","Jio IPO money paid off ₹8,800 crore of loans."]
if __name__=="__main__" and not {"quick","r17","r18","r19","r20"} & set(sys.argv):
    alone="Reliance cleared ₹8,800 crore of debt."
    PAID="Reliance cleared the ₹8,800 crore of debt on 5 October."
    for turn in (0,1):
        base=REV if turn else ART; o=" [article reversed]" if turn else ""
        add=lambda *x: (" ".join(x)+"\n\n"+base) if turn else base+"\n\n"+" ".join(x)+"\n"
        run('1a repayment alone, plain line'+o,add(PAID),[alone])
        run('1b repayment alone, IPO line, retry, retry, plan\'s own line'+o,add(PAID),bad)
        run('2 planned IPO funding and a confirmed repayment'+o,add("The Jio IPO is planned to fund the repayment.",PAID),bad)
        run('3 conflicting funding: a bank loan'+o,add("Reliance cleared the ₹8,800 crore of debt on 5 October with a loan from State Bank."),[*bad[:2],alone])
        run('4 the IPO funding confirmed'+o,add("Reliance cleared the ₹8,800 crore of debt on 5 October with the proceeds of the Jio IPO."),[bad[0]])
    run('5 the plan\'s own line claims the IPO as well: nothing is let through',ART+"\n\n"+PAID,bad,own=bad[0])


if not {"r17","r18","r19","r20"} & set(sys.argv):
    U=re.sub(r'<!--.*?-->','',Path('/home/user/trial/news/inbox/urban-company-jump-8-record/article.md').read_text(),flags=re.S)
    u=dict(own="Large investors bought the new shares.",fact="Urban Company raised ₹2,500 crore through a qualified institutional placement.",head="Urban Company has new money",dek="Its shares hit a record.",who="Urban Company",kick="Urban Company")
    run('unrelated story: Urban Company, the money from the IPO',U,["Urban Company raised ₹2,500 crore through its IPO.","Urban Company used its IPO to raise ₹2,500 crore.","Thanks to its IPO, Urban Company raised ₹2,500 crore."],**u)
    run('unrelated story: Urban Company, the share sale the article names',U,["Urban Company raised ₹2,500 crore through its QIP."],**u)
    from importlib import import_module
    sys.path.insert(0,'/home/user/trial/engine'); R=import_module('test_story_line').RATIO
    g=dict(own="Private insurers stayed below premium in both years.",fact="Motor claims at state-run insurers were 110.3% of premium in FY26 and at private insurers about 74%.",head="Two groups of insurers, two results",dek="State-run insurers' claims exceeded premium in FY26.",who="insurers",kick="Motor claims")
    run('ratios: the private group told as above premium',R,["Private insurers' claims exceeded premium in FY26.","Insurers' motor claims exceeded premium in FY26.","State-run insurers' claims exceeded premium in FY22."],**g)
    run('ratios: each group with its own',R,["Private insurers' claims stayed below premium in FY26."],**g)


if "r17" in sys.argv:
    RE="Reliance repaid ₹8,800 crore of debt."; ipo="Reliance repaid ₹8,800 crore of debt with the Jio IPO money."
    three=[ipo,"Reliance used the Jio IPO to repay ₹8,800 crore of debt.",RE]; all3=[ipo,"Reliance used the Jio IPO to repay ₹8,800 crore of debt.","Thanks to the Jio IPO, Reliance repaid ₹8,800 crore of debt."]
    run('funds from a bank loan, not the Jio IPO; the third answer is the plain repayment',ART+"\n\n"+RE+" Funds came from a bank loan, not the Jio IPO.\n",three)
    run('the same, wrong three times',ART+"\n\n"+RE+" Funds came from a bank loan, not the Jio IPO.\n",all3)
    run('funds from the Jio IPO for a separate acquisition, wrong three times',ART+"\n\n"+RE+" Funds came from the Jio IPO for a separate acquisition.\n",all3)
    run('funds for the repayment from the Jio IPO',ART+"\n\n"+RE+" Funds for the repayment came from the Jio IPO.\n",[ipo])
    head="# Alpha Mills cuts its debt\n2026-12-01T18:38:54+05:30\n\nAlpha Mills makes cloth in Surat. "
    q=dict(own="The money went to its banks.",head="Alpha Mills owes less now",dek="It makes cloth in Surat.",who="Alpha Mills",kick="Alpha Mills",fact="Alpha Mills repaid ₹500 crore in Q1 FY27.")
    run('Q1 this financial year, told as Q2',head+"Alpha Mills repaid ₹500 crore in Q1 this financial year.\n",["Alpha Mills repaid ₹500 crore in Q2.","Alpha Mills repaid ₹500 crore in Q2 FY27.","Alpha Mills repaid ₹500 crore in Q1 FY27."],**q)
    run('the same, wrong three times',head+"Alpha Mills repaid ₹500 crore in Q1 this financial year.\n",["Alpha Mills repaid ₹500 crore in Q2.","Alpha Mills repaid ₹500 crore in Q2 FY27.","In Q2, Alpha Mills repaid ₹500 crore."],**q)
    u=dict(own="The plant is in Rajasthan.",head="Tata Power adds a solar plant",dek="The plant is in Rajasthan.",who="Tata Power",kick="Tata Power",fact="Tata Power bought a ₹3,200 crore solar plant in Q2 FY27.")
    art="# Tata Power buys a plant\n2026-12-01T18:38:54+05:30\n\nTata Power bought a ₹3,200 crore solar plant in the second quarter this fiscal year. The cash came from bank loans, not its QIP. The plant is in Rajasthan.\n"
    run('unrelated control: Tata Power, wrong money, wrong quarter, then right',art,["Tata Power bought a ₹3,200 crore solar plant with its QIP money.","Tata Power bought a ₹3,200 crore solar plant in Q3 FY27.","Tata Power bought a ₹3,200 crore solar plant in Q2 FY27."],**u)

if "r20" in sys.argv:
    SHOTS={}
    U=re.sub(r'<!--.*?-->','',Path('/home/user/trial/news/inbox/urban-company-jump-8-record/article.md').read_text(),flags=re.S)
    sys.path.insert(0,'/home/user/trial/studio/benchmarks/creative-trial/evidence/generalisation')
    print("DIRECT, the validator alone, the saved article as it stands and with Codex's sentence added")
    import slides20
    for more in ("","+The shares were received by institutional investors."):
        for l in ("Institutional investors received ₹2,500 crore of shares.","The ₹2,500 crore of shares were received by institutional investors.","Institutional investors received the money, ₹2,500 crore.","The ₹2,500 crore was received by institutional investors.","The company received ₹2,500 crore.","The company received ₹2,500 crore of shares."):
            g=slides20.held(slides20.U(l),slides20.text(slides20.URBAN+more)); print("  ","held  " if g else "passes",l,more)
    u=dict(own="Institutional investors got ₹2,500 crore of new shares.",fact="Urban Company raised ₹2,500 crore through a qualified institutional placement.",head="Urban Company has new money",dek="Its shares hit a record.",who="Urban Company",kick="Urban Company")
    wrong=["Institutional investors received the money, ₹2,500 crore.","The ₹2,500 crore was received by institutional investors.","The company received ₹2,500 crore of shares."]
    P=U+"\n\nThe shares were received by institutional investors.\n"
    run('C1 three reversed answers, the plan\'s own line is right',U,wrong,**u)
    run('C2 three reversed answers, the plan\'s own line is reversed too',U,wrong,**{**u,"own":"Institutional investors got the ₹2,500 crore."})
    run('C3 reversed twice, then right, active',U,[*wrong[:2],"Institutional investors received ₹2,500 crore of shares."],**u)
    run('C4 with "The shares were received by institutional investors" in the article: reversed, then right, passive',P,[wrong[0],"The ₹2,500 crore of shares were received by institutional investors."],**u)
    run('C5 reversed, then the company gets the cash',P,[wrong[2],"The company received ₹2,500 crore, and institutional investors received the shares."],**u)
    Path('/tmp/w/gen/shots.json').write_text(json.dumps(SHOTS,ensure_ascii=False,indent=1))

if "r19" in sys.argv:
    SHOTS={}
    head="# Alpha Mills cuts its debt\n2026-12-01T18:38:54+05:30\n\nAlpha Mills makes cloth in Surat. "
    rep="Alpha Mills repaid ₹500 crore in Q1 this financial year."
    ok="That leaves the cloth maker with less to repay."
    q=dict(own="The money went to its banks.",head="Alpha Mills owes less now",dek="It repaid ₹500 crore in Q1 FY27.",who="Alpha Mills",kick="Alpha Mills",fact="Alpha Mills repaid ₹500 crore in Q1 FY27.")
    bad=["The money went to its banks.","Alpha Mills repaid its banks in the first quarter.","Its banks received the money."]
    conf=" Its bankers have confirmed the payment."
    run('B1 bankers only confirmed the payment; the plan\'s own line names them too',head+rep+conf+"\n",bad,**q)
    run('B2 the same article, the plan\'s own line leaves the receiver out',head+rep+conf+"\n",bad,**{**q,"own":ok})
    run('B3 bankers confirmed the payment to bondholders: banks refused, bondholders accepted',head+rep+" Its bankers confirmed the payment to bondholders.\n",[bad[0],"The money went to its bondholders."],**{**q,"own":ok})
    run('B4 the payment was processed by its banks',head+rep+" The payment was processed by its banks.\n",bad,**{**q,"own":ok})
    run('B5 the article names the banks as the receivers',head+rep+" The money went to its banks.\n",[bad[0]],**q)
    run('B6 a paraphrase that does tell receipt',head+rep+" Its bankers have been paid in full.\n",[bad[0]],**q)
    u=dict(own="Its shares hit a record.",fact="Urban Company raised ₹2,500 crore through a qualified institutional placement.",head="Urban Company has new money",dek="It sold new shares through a QIP.",who="Urban Company",kick="Urban Company")
    U=re.sub(r'<!--.*?-->','',Path('/home/user/trial/news/inbox/urban-company-jump-8-record/article.md').read_text(),flags=re.S)
    run('U3 unrelated saved story: who got the money, who got the shares',U,["The money went to institutional investors.","The shares went to its founders.","The new shares went to institutional investors."],**u)
    Path('/tmp/w/gen/shots.json').write_text(json.dumps(SHOTS,ensure_ascii=False,indent=1))

if "r18" in sys.argv:
    SHOTS={}
    head="# Alpha Mills cuts its debt\n2026-12-01T18:38:54+05:30\n\nAlpha Mills makes cloth in Surat. "
    rep="Alpha Mills repaid ₹500 crore in Q1 this financial year."
    q=dict(own="The money went to its banks.",head="Alpha Mills owes less now",dek="It repaid ₹500 crore in Q1 FY27.",who="Alpha Mills",kick="Alpha Mills",fact="Alpha Mills repaid ₹500 crore in Q1 FY27.")
    bad=["The money went to its banks.","Alpha Mills repaid its banks ₹500 crore in Q1 FY27.","Its lenders were paid ₹500 crore."]
    run('A1 creditor not named, three wrong answers, and the plan\'s own line names the banks',head+rep+"\n",bad,**q)
    run('A2 creditor not named, three wrong answers, the plan\'s own line is supported',head+rep+"\n",bad,**{**q,"own":"Alpha Mills makes cloth in Surat."})
    run('A3 the article names the banks',head+rep+" The money went to its banks.\n",["The money went to its banks."],**q)
    run('A4 a paraphrase: the article speaks of its bankers',head+rep+" Its bankers have confirmed the payment.\n",["The money went to its banks."],**q)
    run('A5 the plain repayment',head+rep+"\n",["Alpha Mills makes cloth, and it repaid ₹500 crore in the first quarter."],**{**q,"dek":"It makes cloth in Surat.","own":"It repaid ₹500 crore in Q1 FY27."})
    P=ART+"\n\nReliance cleared the ₹8,800 crore of debt on 5 October.\n"
    run('J1 the plan\'s headline still expects what is done',P,["Reliance cleared ₹8,800 crore of debt."])
    run('J2 the headline tells it as done',P,["Reliance cleared the ₹8,800 crore of debt on 5 October."],head="Reliance has cleared its debt",dek="The company calls itself cash rich.",own="The debt was ₹8,800 crore.",fact="Reliance cleared the ₹8,800 crore of debt on 5 October.")
    run('J3 the article only expects it',ART,["Its debt was ₹8,800 crore in the September quarter."])
    u=dict(own="The shares went to institutional investors.",fact="Urban Company raised ₹2,500 crore through a qualified institutional placement.",head="Urban Company has new money",dek="Its shares hit a record.",who="Urban Company",kick="Urban Company")
    U=re.sub(r'<!--.*?-->','',Path('/home/user/trial/news/inbox/urban-company-jump-8-record/article.md').read_text(),flags=re.S)
    run('U1 unrelated saved story, wrong receivers twice, then right',U,["The ₹2,500 crore of shares went to its founders.","The shares went to retail investors.","Urban Company raised ₹2,500 crore, and the shares went to institutional investors."],**u)
    run('U2 the same story, the plan\'s own line names the wrong receivers',U,["The ₹2,500 crore of shares went to its founders.","The shares went to retail investors.","The shares went to its employees."],**{**u,"own":"The shares went to its founders."})
    Path('/tmp/w/gen/shots.json').write_text(json.dumps(SHOTS,ensure_ascii=False,indent=1))
