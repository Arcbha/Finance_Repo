"""a code-only reading of one reader question: minor (True) or blocking (False). Anything it does not know blocks.
Rules written on the 49 questions of the looks whose desk had passed; the 110 others were labelled first and never used to write it."""
import re
UNSURE=re.compile(r"(?i)could(?: not|n't) tell|can(?:not|'t) tell|do(?: not|n't) know|misread|could (?:also |still )?(?:be|mean|sound)|may (?:take|or may)|\bwhether\b|contradict|clash|compar|reads? as|\bnot (?:sure|clear)|unclear|garbled|broken|typo|never (?:explained|expanded)|(?:is|are) not explained|unexplained|not explained")
FIGURE=re.compile(r"(?i)\b(?:share|percent|per cent|%|fraction|\d+ ?%) ?(?:of what|is of)|of what\b|share of\b|which (?:year|month|quarter|date|index|close)|what (?:date|period|time|year)|\bperiod\b|\bwhen\b|what .{0,40}measured|measured from|how (?:large|big|much|many)|no (?:year|date|earlier|previous)|year is not|some earlier|\b(?:did|do|does|had) not .{0,20}yet|not yet|valued at")
MEANT=re.compile(r"(?i)(?:guess|work out|infer|decode|tell|see)\b.{0,90}?\b(?:means?|meant|is|was|as|to be|refers|points)\b|simply (?:means|to be)")
LATER=re.compile(r"(?i)(?:only|until) .{0,40}(?:explain\w*|named?|confirmed)?.{0,30}slide \d|only explained on slide \d")
WHY=re.compile(r"(?i)^(?:I had to guess why|The slide does not say why|It does not say why)")
def minor(line,why):
    if UNSURE.search(why) or FIGURE.search(why) or re.search(r"(?i)picture|image|photo",line): return False
    return bool(MEANT.search(why) or LATER.search(why) or WHY.search(why))
