from PIL import Image
from src.agent import select_topics, text_card, TOPICS, prompt_for_topic

def test_unique_topics():
    topics = select_topics([], 3, "2026-12-23")
    assert len(topics) == len(set(topics)) == 3

def test_exclude_recent():
    assert TOPICS[0] not in select_topics([TOPICS[0]], 3, "seed")

def test_card(tmp_path):
    path = tmp_path / "test.png"
    text_card("What is a vector database?", path, 1, 5)
    assert Image.open(path).size == (1080, 1920)

def test_prompt():
    assert "exactly 5" in prompt_for_topic("Python")


def test_dsa_curriculum():
    from src.dsa import validate, lesson_script
    validate()
    assert select_topics([],3,"seed")[0]=="Two Sum"
    assert select_topics(TOPICS,3,"seed")==[]
    for topic in TOPICS:
        script=lesson_script(topic)
        assert len(script["lesson"]["narration"])==6
        assert script["lesson"]["steps"]


def test_tracker_curriculum_and_history():
    from src.dsa_catalog import CATALOG, build_script
    import json
    from pathlib import Path
    history = json.loads(Path("data/topics.json").read_text())
    assert set(history).issubset(set(TOPICS))
    assert len(CATALOG) == 16
    assert not set(select_topics(history, 3, "seed")) & set(history)
    for topic in CATALOG:
        script = build_script(topic)
        lesson = script["lesson"]
        assert len(lesson["narration"]) == 6
        assert lesson["brute_cost"] and lesson["insight"] and lesson["complexity"]
        assert lesson["trace"][-1]["result"] is not None
        assert all(x["spoken"] for x in lesson["steps"])
        assert lesson["narration"][3] == " ".join(x["spoken"] for x in lesson["steps"])

def test_tracker_algorithms_edge_cases():
    from src.dsa_catalog import (merge_sorted, remove_element, remove_duplicates, majority_element,
        rotate_array, length_last_word, common_prefix, roman_to_integer, gas_station)
    assert merge_sorted([0], [1], 0) == [1]
    assert merge_sorted([1], [], 1) == [1]
    assert merge_sorted([4,0], [1], 1) == [1,4]
    assert remove_element([3,3],3) == 0
    assert remove_element([],3) == 0
    a=[0,0,1,1,2]
    assert remove_duplicates(a)==3 and a[:3]==[0,1,2]
    assert remove_duplicates([])==0
    assert majority_element([1,2,1])==1
    assert rotate_array([1,2,3],4)==[3,1,2]
    assert rotate_array([],3)==[]
    assert rotate_array([1,2],0)==[1,2]
    assert length_last_word("  hello   ")==5
    assert length_last_word("   ")==0
    assert common_prefix(["","ab"])==""
    assert common_prefix(["a","a"])=="a"
    assert roman_to_integer("MCMXCIV")==1994
    assert gas_station([2,3,4],[3,4,3])==-1
    assert gas_station([3],[3])==0


def test_math_and_backtracking_edge_cases():
    from src.dsa_catalog import integer_to_roman, excel_column, pascal_triangle, subsets, generate_parentheses, permutations
    assert integer_to_roman(1994)=="MCMXCIV"
    assert excel_column(26)=="Z" and excel_column(27)=="AA"
    assert pascal_triangle(0)==[] and pascal_triangle(1)==[[1]]
    assert subsets([])==[[]]
    assert generate_parentheses(0)==[""] and len(generate_parentheses(3))==5
    assert permutations([])==[[]] and len(permutations([1,2,3,4]))==24
    a=[1,2,3]
    permutations(a)
    assert a==[1,2,3]


def test_teaching_beats_cover_every_topic():
    from src.dsa import lesson_script
    from src.teaching import GUIDE, build_beats
    assert set(GUIDE) == set(TOPICS)
    for topic in TOPICS:
        lesson = lesson_script(topic)
        beats = build_beats(lesson)
        assert [b["stage"] for b in beats[:3]] == ["problem","baseline","insight"]
        assert [b["stage"] for b in beats[-4:]] == ["code","code","edge","result"]
        assert all(b["spoken"] and b["detail"] for b in beats)
        assert len([b for b in beats if b["stage"]=="walk"]) >= 2
        lines=lesson["lesson"]["code"].splitlines()
        assert all(0 <= b["highlight"] < len(lines) for b in beats if b["stage"]=="code")
        assert beats[-1]["detail"] == lesson["lesson"]["answer"]
        assert beats[-1]["extra"] == lesson["lesson"]["complexity"]

def test_teaching_audio_timeline(tmp_path):
    from src.teaching import render_teaching_voice
    import asyncio, json, wave
    async def fake_speech(text, path, subs):
        # Use a PCM fixture (ffmpeg detects the format from its bytes).
        with wave.open(str(path),"wb") as w:
            w.setparams((1,2,24000,0,"NONE","not compressed"))
            w.writeframes(b"\x00\x00"*24000)
        (path.parent/"words.json").write_text(json.dumps([[0.1,0.8,text]]))
    beats=[dict(spoken="first"),dict(spoken="second")]
    timeline,words,total=asyncio.run(render_teaching_voice(beats,tmp_path,fake_speech))
    assert timeline[0]["start"]==0
    assert timeline[1]["start"]==timeline[0]["end"]==1.35
    assert timeline[1]["end"]==total==2.7
    assert abs(words[1][0]-1.45)<1e-9
    with wave.open(str(tmp_path/"voice.wav"),"rb") as w:
        assert w.getnframes()/w.getframerate()==total


def test_edge_outage_restarts_entire_lesson_with_fallback(tmp_path):
    from src.teaching import render_teaching_voice
    import asyncio, json, wave
    edge_calls, fallback_calls=[],[]
    async def fixture(text,path,subs):
        with wave.open(str(path),"wb") as w:
            w.setparams((1,2,24000,0,"NONE","not compressed"))
            w.writeframes(b"\x00\x00"*24000)
        (path.parent/"words.json").write_text(json.dumps([[0,1,text]]))
    async def edge(text,path,subs):
        edge_calls.append(text)
        if text=="second":
            raise ConnectionError("simulated close code 1006")
        await fixture(text,path,subs)
    async def fallback(text,path,subs):
        fallback_calls.append(text)
        await fixture(text,path,subs)
    beats=[dict(spoken="first"),dict(spoken="second")]
    timeline,words,total=asyncio.run(render_teaching_voice(beats,tmp_path,edge,fallback,retry_delay=0))
    assert edge_calls==["first","second","second"]
    assert fallback_calls==["first","second"]
    assert all(x["voice_engine"]=="piper" and x["caption_mode"]=="sentence" for x in timeline)
    assert timeline[1]["start"]==timeline[0]["end"]==1.35
    assert total==2.7
    with wave.open(str(tmp_path/"voice.wav")) as w:
        assert w.getnframes()/w.getframerate()==total


def test_preview_topic_case_insensitive():
    from src.agent import canonical_topic
    import argparse
    assert canonical_topic("Remove element") == "Remove Element"
    assert canonical_topic("  REMOVE   ELEMENT  ") == "Remove Element"
    assert canonical_topic("  ") == ""
    try:
        canonical_topic("unknown lesson")
    except argparse.ArgumentTypeError:
        pass
    else:
        raise AssertionError("Unknown topic must be rejected")
