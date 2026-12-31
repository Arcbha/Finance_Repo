"""the repayment and the money it came from, apart (E-700)"""
import sys,re; sys.path.insert(0,'/home/user/trial/engine')
import status_words as Z
from test_status_words import JIO
P1="Reliance cleared the ₹8,800 crore of debt on 5 October."
ART={"repayment alone":[*JIO,P1],"planned funding, confirmed repayment":[*JIO,"The Jio IPO is planned to fund it.",P1],"conflicting funding":[*JIO,"Reliance cleared the ₹8,800 crore of debt on 5 October with a loan from State Bank."],"funding confirmed":[*JIO,"Reliance cleared the ₹8,800 crore of debt on 5 October with the Jio IPO proceeds."],"funding confirmed in the next sentence":[*JIO,P1,"The money came from the Jio IPO."]}
MENTION=["Reliance cleared the ₹8,800 crore of debt on 5 October, before the Jio IPO.","Reliance, which plans the Jio IPO, cleared the ₹8,800 crore of debt on 5 October.","Reliance cleared the ₹8,800 crore of debt on 5 October with bank loans and not with the Jio IPO.","Reliance cleared the ₹8,800 crore of debt on 5 October, ahead of the Jio IPO."]
YES=["Reliance cleared the ₹8,800 crore of debt on 5 October using net proceeds of the Jio Platforms IPO.","Proceeds of the Jio IPO repaid the ₹8,800 crore of Reliance debt.","Reliance used the Jio IPO proceeds to repay the ₹8,800 crore of debt."]
L=[("Reliance cleared ₹8,800 crore of debt.",(1,1,1,1,1)),("Reliance cleared ₹8,800 crore of debt with the Jio IPO money.",(0,0,0,1,1)),("Reliance used the Jio IPO to clear ₹8,800 crore of debt.",(0,0,0,1,1)),("Thanks to the Jio IPO, Reliance cleared ₹8,800 crore of debt.",(0,0,0,1,1)),("Jio IPO money cleared ₹8,800 crore of Reliance debt.",(0,0,0,1,1)),("Reliance cleared ₹8,800 crore of debt. The Jio IPO paid for it.",(0,0,0,1,1))]
def look(x,a): return [w for _,w in Z.faults({'slides':[{'type':'cover','title':'x'},{'heading':'H','dek':x}]},['2026-12-01\n\n'+' '.join(a)])]
if __name__=="__main__":
  for order in (1,-1):
    print("in order" if order==1 else "reversed")
    for x,want in L:
      for (n,a),ok in zip(ART.items(),want):
        if order==-1 and n.endswith("next sentence"): continue
        r=look(x,a[::order]); print('OK ' if (not r)==bool(ok) else 'BAD','held  ' if r else 'passes',n,'|',x,'|',(r or [''])[0][-90:])
  for a,ok in [(m,0) for m in MENTION]+[(m,1) for m in YES]:
    r=look(L[1][0],[*JIO,a]); print('OK ' if (not r)==bool(ok) else 'BAD','held  ' if r else 'passes',a)
