from src.dsa import LESSONS, lesson_script
from src.story import make_story, build_render_plan, write_captions
from src.dsa_catalog import binary_search

def test_all_stories_have_distinct_worlds():
    plans=[make_story(lesson_script(topic)) for topic in LESSONS]
    assert len({p["environment"] for p in plans})==len(plans)==19
    for plan in plans:
        assert plan["beats"][0]["spoken"].endswith("?")
        assert plan["beats"][-1]["spoken"].endswith("?")
        assert all(b["spoken"] and b["rows"] and all(b["rows"]) for b in plan["beats"])

def test_binary_story():
    p=make_story(lesson_script("Binary Search"))
    checks=[b["range"][1] for b in p["beats"] if b["stage"]=="walk"]
    assert checks==[500,750,625,687,718,734,726,730,732,731]
    assert binary_search([1,3,5],3)==1
    assert binary_search([1,3,5],2)==-1

def test_render_plan_and_fallback_captions(tmp_path):
    p=make_story(lesson_script("Binary Search"))
    beat=dict(p["beats"][0],start=0,end=3,words=[(0,3,"One two three four five six seven eight nine ten")],caption_mode="sentence")
    r=build_render_plan(p,[beat],tmp_path)
    assert (r["beats"][0]["first"],r["beats"][0]["last"])==(1,18)
    out=tmp_path/"captions.ass"
    write_captions([beat],p,out)
    assert "One two three four five" in out.read_text()
    assert "six seven eight nine ten" in out.read_text()
