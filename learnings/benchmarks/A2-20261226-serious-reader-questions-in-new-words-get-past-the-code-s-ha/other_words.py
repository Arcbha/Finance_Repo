"""synthetic: a serious question in other words, alone in an otherwise clean review where the desk wrongly calls it minor"""
import sys;sys.path.insert(0,'engine');import cold_read as C
good={'what':'one two three four five six','why':'one two three four five six','soWhat':'one two three four five six','score':4,'repeats':[]}
Q={'wrong figure':["The amount here is not the same as the one on the cover.","This figure differs from the one two slides earlier.","The total is larger than the parts it is made of.","The rows do not sum to the total above them.","The loss here is called a profit on slide 2."],
'wrong direction':["The picture shows a fall but the text says a rise.","I first took this as a gain, but it is a loss.","The arrow points up while the line says the price fell."],
'missing fact':["I can't tell how much money counts as small.","I can’t tell what this is a share of.","The slide leaves out what the price was before.","There is no earlier figure to compare it with.","Lacks the date of the offer.","I had to guess the year.","It leaves me without the size of the deal.","I had to guess who the seller is."],
'two readings':["I had to guess if these are customer deposits or certificates.","Took me two reads to see that the seller is the parent, not the company.","I assumed the loan was to the bank, but it may be from it.","It is ambiguous who pays."],
'misleading claim':["This makes the listing sound certain.","It overstates what the regulator decided.","It suggests everyone gets the money.","The headline promises more than the slide shows."]}
hole=0;n=0
for k,v in Q.items():
    for w in v:
        q={**good,'confusions':[{'slide':3,'line':'x','why':w}],'desk':{'verdict':'PASS','voice':'PASS','fixes':[],'figures':[],'question':{'slide':3,'understood':True,'missing':'none','kind':'minor'}}}
        n+=1
        if C.minor_question('/none',q): hole+=1; print('LET THROUGH |',k,'|',w)
print(hole,'of',n)
