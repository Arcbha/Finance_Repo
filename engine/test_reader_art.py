import pytest
import headline
import marks
import print_scene
import reader_art as R
import share_words
import told_pages
from PIL import Image

SOURCE = ["In November 2026 PhonePe led with a share of 44.9% and Google Pay with 31.4%. The combined market share of PhonePe and Google Pay fell to 76.81%."]
NAMES = ["PhonePe","Google Pay"]
BASE = "Zen Holdings could raise its stake in Yes Bank from 24.9% to 62%."
REST = "The stake could rise to 71.42% if all shares are tendered."
PACK = [{"id":"F1","status":"OK","text":BASE+" "+REST,"rests":REST}]


@pytest.mark.parametrize("line,fail", [
    ("Zen would own 62% if no shares are tendered.", False),
    ("Zen would own 62% if approved.", True),
    ("Zen would own 62% if everyone sells.", True),
    ("Zen could hold 71.42% if everyone sells.", False),
    ("Zen could hold 71.42% if nobody sells.", True)])
def test_scenario_rechecks_each_use(line,fail):
    s = [{"title":line,"cite":"F1"}, {"heading":REST,"cite":"F1"}]
    assert bool(list(R.tender_issues(s,PACK))) == fail
    assert bool(list(R.tender_issues(s[::-1],PACK))) == fail


@pytest.mark.parametrize("unit,bad", [("UPI payments", False), ("rupees spent via UPI",True)])
def test_measure(unit,bad):
    s = {"slides":[{"heading":"PhonePe and Google Pay", "dek":f"Together they handled about three in four {unit} in November 2026."}]}
    assert bool(share_words.faults(s,SOURCE)) == bad


def test_reference_protected():
    obj = {"shows":"a tea and a fridge","visible":["tea","fridge"],"relations":["one each"],"crop":"wide","light":"day"}
    a = {"art":{"order":obj}}
    b = {"art":{"ref":["one"],"order":dict(obj,borrow={"from":"one","technique":"engraving","seen":"fridge door"})}}
    assert R.art_value(b)>R.art_value(a)
    assert R.repeated(dict(obj,colour="red"),[obj])
    assert not R.repeated(dict(obj,crop="detail"),[obj])
    for _ in range(2):
        assert "same scene" in told_pages.may_buy("",{"slides":[{},{"pictureOrder":obj},{"pictureOrder":dict(obj,colour="blue")}]},3,[])


def test_hook_keeps_fact_veto():
    own = {"heading":"PhonePe and Google Pay get another year","dek":"Each has until December 2027 to meet the cap."}
    h = "Two apps handled about three in four UPI payments"
    stronger = {"heading":h,"dek":"PhonePe and Google Pay have until December 2027.","rank":2}
    rows = [dict(own,rank=1),stronger]
    assert headline.pick(own,rows,lambda x:True,h)==stronger
    assert headline.pick(own,rows,lambda x:False,h)==own


def test_plates(tmp_path):
    assert print_scene.eligible("About three in four UPI payments",dict(zip(NAMES,[44.9,31.4])),None,[])=="tickets"
    assert not print_scene.eligible("About three in four UPI payments",dict(zip(NAMES,[30,31.4])),None,[])
    assert not print_scene.eligible("A majority owner",{},None,[])
    for names,kind in [(NAMES,"tickets"),(["Yes Bank"],"seat")]:
        path=tmp_path/(kind+".png")
        assert print_scene.plate(names,{},path,kind)
        with Image.open(path) as img:
            assert img.size==(1080,1350)
    assert not print_scene.plate(["Unknown"],{},tmp_path/"bad.png","seat")


@pytest.mark.parametrize("reverse",[True,False])
def test_one_target_two_buyers(monkeypatch,reverse):
    f = dict(PACK[0],text="Yes Bank's board approved a proposal for Zen Holdings to raise its stake from 24.9% to 62%.")
    need = {"id":"F2","status":"OK","needs":["approval"],"text":"Orion Group needs approval for Yes Bank."}
    facts=[f,need]
    s={"slides":[{},{"heading":"Zen would hold 62% of Yes Bank","cite":"F1"},{}]}
    monkeypatch.setattr(marks,"post",lambda slug:(s,facts[::-1] if reverse else facts,{}))
    assert marks.stake_told("x",["Yes Bank"],"Yes Bank could get a majority owner") is None
    facts.append(dict(need,id="F3",text="Zen Holdings needs approval for Yes Bank."))
    assert marks.stake_told("x",["Yes Bank"],"Yes Bank could get a majority owner")["awaits"]


def test_avoid_brand_flood():
    plan = {str(n): {"palette":{"ground":g},"type":"#FFFFFF"} for n,g in enumerate(["#571092","#571092","#122F32"],1)}
    colour = {"brand":{"Company":{"hex":"#571092"}},"slides":plan}
    spec={"slides":[{}, {}, {}]}
    assert marks.carry(colour,spec,{"all":["Company"]})
    assert plan["2"]["palette"]["ground"]=="#122F32"
    assert not marks.carry(colour,spec,{"all":["Company"]})


def test_deadline_is_not_share_period():
    h = "Two apps handled about three in four UPI payments."
    line = "PhonePe and Google Pay in November 2026. Each has until 31 December 2027 to meet the 30% cap."
    def errors(x):
        return share_words.faults({"slides":[{"title":h,"sub":x}]},SOURCE)
    assert not errors(line)
    assert errors(line.replace("November","October"))


def test_real_path_keeps_art_and_uses_tickets(monkeypatch,tmp_path):
    import deal_words
    monkeypatch.setattr(marks,"on",lambda slug:True)
    monkeypatch.setattr(marks,"ROOT",tmp_path)
    monkeypatch.setattr(marks,"post",lambda slug:({},[],{"gaps":[],"lead":NAMES}))
    monkeypatch.setattr(deal_words,"articles",lambda slug:SOURCE)
    claim={"lines":["Two apps handled","about three in four","UPI payments"]}
    a={"claim":claim,"id":"a","art":{"order":{"shows":"receipts","borrow":{"from":"ref","technique":"etching","seen":"paper"}},"ref":["ref"]}}
    c={"claim":dict(claim),"id":"c","art":{}}
    for _ in range(2):
        result=marks.cover("trial",{"cover_spec":{"options":[a,c]}})
        assert "tickets" in result[-1]
        assert a["art"]["ref"]==["ref"]
        assert (tmp_path/c["art"]["src"]).is_file()


@pytest.mark.parametrize("fields,refuse", [
    ({"title":"Zen would own 62%.","sub":"If no shares are tendered."},False),
    ({"heading":"Zen could own 71.42%.","dek":"If not all shares are tendered."},True),
    ({"heading":"Zen could own 71.42%.","dek":"If every shareholder sells."},False),
    ({"heading":"Zen could own 62%","cta":"If no shares are tendered"},True),
    ({"rows":[{"name":"Zen stake","value":"62%","change":"if nobody sells"}]},False),
    ({"rows":[{"name":"Zen stake","value":"62%"},{"name":"If nobody sells","value":"—"}]},True),
    ({"copy":["Zen would own 62% if nobody sells or 71.42% if everyone sells."]},False),
    ({"copy":["Zen would own 62% if everyone sells or 71.42% if nobody sells."]},True),
])
def test_split_scenarios(fields,refuse):
    slide = dict(fields,cite="F1")
    assert bool(list(R.tender_issues([slide],PACK))) == refuse


def test_offer_size_can_precede_holding():
    line = "If the entire 26% offer is taken up, the stake could reach 71.42%."
    pack = [dict(PACK[0],rests=line,text=BASE+" "+line)]
    assert list(R.tender_issues([{"heading":"Zen would own 71.42%","cite":"F1"}],pack))


def test_cosmetic_repeat_beyond_adjacent_slides():
    one = {"shows":"A blue tractor pulls a trailer", "setting":"farm", "crop":"wide"}
    two = dict(one,shows="The red tractor pulls a trailer.")
    slides = [{},{"pictureOrder":one},{},{},{},{},{"pictureOrder":two}]
    assert R.scene_conflict(slides,7,two,{})
    assert not R.scene_conflict(slides,7,dict(two,shows="Farmer weighing the grain"),{})


def test_non_offer_is_unchanged():
    rest = "If all workers sell their shares, public ownership could reach 71.42%."
    pack = [dict(PACK[0],rests=rest,text=BASE+" "+rest)]
    assert not list(R.tender_issues([{"heading":"Zen could hold 62%","cite":"F1"}],pack))
