"""Original, curated question-first visual stories for every verified DSA lesson.

The story changes the presentation, not the underlying tested algorithm. The
renderer receives only data (never executable model-generated code).
"""
from __future__ import annotations
import asyncio, json, math, os, subprocess, wave
from pathlib import Path

# Each setting, prop and story is independently authored. Each entry:
# environment, prop, character, question, setup, intuition, audience question.
STORIES = {
 "Two Sum": ("Night market", "price", "Maya", "Can you buy two snacks for exactly six coins without checking every pair?", "Maya has snack prices three, two, four and eight, and exactly six coins.", "Instead of trying all pairs, remember each price as you walk past it. Ask what price would complete six.", "What if the two prices are both three?"),
 "Contains Duplicate": ("Museum ticket gate", "ticket", "Noah", "Can a museum spot a copied ticket without comparing every ticket against every other ticket?", "Noah is scanning tickets numbered one, two, three and one.", "Keep a set of the ticket numbers already scanned. A number that is already in the set is a repeat.", "Would an empty set of tickets contain a duplicate?"),
 "Best Time to Buy and Sell Stock": ("Fruit market", "price", "Asha", "If mango prices change every day, when should you buy and sell to make the biggest profit?", "Asha sees the prices seven, one, five, three, six and four, in that order. She can buy once and sell later.", "Remember the cheapest price so far. At each new price, compare the possible profit with the best profit already found.", "What if the price only goes down?"),
 "Merge Sorted Array": ("Train sorting yard", "coach", "Ravi", "How can two sorted trains join into one sorted line without another track?", "Ravi has carriages one, three and five, three empty spaces, and a second train with two, four and six.", "Compare the last unread carriages. Move the larger one into the last free space, so we never destroy a carriage we still need.", "Why is filling from the front risky?"),
 "Remove Element": ("Recycling workshop", "crate", "Leo", "Can you remove every damaged box without building another shelf?", "Leo's shelf contains three, two, two and three. All boxes labelled three must be excluded.", "Read every box in order. Keep a write position for the next box we want, and only move it when a box is kept.", "What happens if every box is damaged?"),
 "Remove Duplicates from Sorted Array": (" record shop", "record", "Mia", "Can you organize a sorted record collection so every album appears just once?", "Mia has records numbered one, one, two, two and three. The duplicates are already next to each other.", "Compare each record with the last one kept. Only write a record when it is different.", "Why does the original sorted order matter?"),
 "Majority Element": ("Election hall", "vote", "Kai", "Can you find the winner of a guaranteed majority vote without counting every candidate separately?", "Kai sees votes two, two, one, one and two. One candidate is guaranteed more than half the votes.", "Cancel a pair of different votes. A true majority can never be completely cancelled by the other votes.", "What would you need to check if a majority were not guaranteed?"),
 "Rotate Array": ("Amusement carousel", "seat", "Nina", "Can you rotate a row of five carousel seats by two places without shifting every seat twice?", "The five seats are ordered one through five. Nina wants the last two seats to move to the front.", "Reverse the entire row, then reverse its first two seats and the remaining three separately.", "What happens if we rotate five seats by seven places?"),
 "Length of Last Word": ("Airport departure board", "letter", "Eli", "Can you count the letters in the last word on a sign without splitting the whole sentence?", "Eli sees the words hi and you, with two blank spaces after you.", "Start at the right edge. Skip blanks, then count letters until another blank or the beginning.", "What if the entire sign is blank?"),
 "Longest Common Prefix": ("Flower shop", "tag", "Ira", "Three flower labels start alike. How much of their text actually matches?", "Ira has tags reading flower, flow and flight.", "Compare the first letters across all tags, then the next letters. The first mismatch stops the shared prefix.", "What if one tag is empty?"),
 "Roman to Integer": ("Ancient museum", "tablet", "Sana", "What number is carved into this ancient stone: X I V?", "Sana finds three Roman symbols. X is ten, I is one, and V is five.", "A smaller symbol before a larger one is subtracted. Otherwise add its value.", "How would you read the numeral I X?"),
 "Gas Station": ("Roadside fuel circuit", "pump", "Arun", "Which petrol station lets you complete a circular road trip without running out of fuel?", "Four stations provide one, two, three and four units. The next roads cost two, three, one and four.", "Whenever the tank becomes negative, skip that whole failed stretch and try the next station. Total fuel must also cover total cost.", "What if the total fuel is smaller than the total cost?"),
 "Integer to Roman": ("Stone engraving studio", "tablet", "Lina", "How do you write forty-nine on a Roman monument without inventing a symbol?", "Lina has a table of standard Roman symbols, including subtractive pairs like X L and I X.", "Take the largest standard value that still fits. Subtract it from the amount, then repeat.", "Which symbols would you use for ninety-four?"),
 "Excel Column Title": ("Office filing room", "folder", "Sam", "Why is column twenty-eight called A B instead of B B in a spreadsheet?", "Sam must label the twenty-eighth filing drawer using letters A through Z, then A A and A B.", "Because A starts at one, subtract one before dividing by twenty-six. The remainder selects a letter.", "What label comes immediately after Z?"),
 "Pascal Triangle": ("Mosaic courtyard", "tile", "Leah", "Can a mosaic artist build a number pyramid without calculating factorials?", "Leah starts with a single tile marked one and wants four rows.", "Every edge tile is one. Each inner tile is the sum of the two tiles above it.", "What would the fifth row look like?"),
 "Generate Subsets": ("Picnic planning table", "basket", "Zoe", "How many different snack combinations can you pack if there are only two choices?", "Zoe can pack snack one, snack two, both, or neither.", "Start with the empty basket. For every new snack, copy every existing basket and add that snack to the copy.", "How many combinations would three snacks create?"),
 "Generate Parentheses": ("Theatre curtain workshop", "arch", "Omar", "Can you arrange two pairs of opening and closing gates so no gate closes before it opens?", "Omar must make all balanced patterns using two opening and two closing brackets.", "Open only while an opening remains. Close only when there is an unmatched opening. That avoids impossible patterns.", "How many patterns can you make with three pairs?"),
 "Permutations": ("Race podium", "medal", "Riya", "How many different finishing orders are possible for three runners?", "Riya has runners one, two and three, and each runner must appear exactly once.", "Fix one runner in first place, arrange the remaining runners, then restore the order and try another first-place runner.", "What if there were four runners?"),
 "Binary Search": ("City library", "book", "Arjun", "Can you find one book out of a thousand in just ten checks?", "Arjun needs book number seven hundred thirty-one. Luckily, all one thousand books are arranged by number.", "Rather than opening each book, check the middle. If the target is higher, keep the right half. If it is lower, keep the left half.", "How many checks would one million sorted books need at most?"),
}
STORIES["Remove Duplicates from Sorted Array"] = ("Record shop", *STORIES["Remove Duplicates from Sorted Array"][1:])

# Visual rows for steps not represented as a simple evolving array.
CUSTOM_ROWS = {
 "Longest Common Prefix": [[["flower","flow","flight"]],[["f","f","f"]],[["fl","fl","fl"]],[["o","o","i"]]],
 "Roman to Integer": [[["X","I","V"]],[["10","+"]],[["10","−1","= 9"]],[["9","+5","= 14"]]],
 "Gas Station": [[["1/2","2/3","3/1","4/4"]],[["0","−1"]],[["1","−1"]],[["2","+2"]],[["3","+2"]]],
 "Integer to Roman": [[["49"]],[["XL","9"]],[["XL","IX"]],[["XLIX"]]],
 "Excel Column Title": [[["28"]],[["27","B"]],[["0","A"]],[["A","B"]]],
 "Generate Subsets": [[["1","2"]],[["∅"]],[["∅","1"]],[["∅","1","2","1,2"]]],
 "Generate Parentheses": [[["(",")","(",")"]],[["("]],[["(())"]],[["()()"]],[["(())","()()"]]],
 "Permutations": [[["1","2","3"]],[["1 2 3","1 3 2"]],[["2 1 3","2 3 1"]],[["3 1 2","3 2 1"]]],
}

# Small, natural closings. The complexity is also shown exactly on screen.
CLOSE = {
 "Two Sum":"A hash map gives expected linear time and linear extra space.",
 "Contains Duplicate":"A hash set gives expected linear time and linear extra space.",
 "Best Time to Buy and Sell Stock":"A running minimum gives linear time and constant extra space.",
 "Merge Sorted Array":"Two pointers from the end give linear time and constant extra space.",
 "Remove Element":"This read and write pointer method takes linear time and constant extra space.",
 "Remove Duplicates from Sorted Array":"Read and write pointers give linear time and constant extra space.",
 "Majority Element":"Boyer Moore voting takes linear time and constant extra space.",
 "Rotate Array":"Three reversals take linear time and constant extra space.",
 "Length of Last Word":"A backward scan takes at most linear time and constant extra space.",
 "Longest Common Prefix":"Character scanning compares at most every relevant character, using constant extra space apart from the output.",
 "Roman to Integer":"A look ahead scan takes linear time with a fixed lookup table.",
 "Gas Station":"The greedy restart method takes linear time and constant extra space.",
 "Integer to Roman":"Greedy decomposition uses a fixed table and work proportional to the output length.",
 "Excel Column Title":"Repeated division by twenty-six takes logarithmic time.",
 "Pascal Triangle":"Building every row takes quadratic time and quadratic output space.",
 "Generate Subsets":"Every extra item doubles the number of subsets, so the output grows exponentially.",
 "Generate Parentheses":"Backtracking generates only valid prefixes. The number of outputs is the Catalan number.",
 "Permutations":"Backtracking produces n factorial arrangements, using linear recursion space apart from the output.",
 "Binary Search":"This is binary search. It takes logarithmic time and constant extra space on sorted data.",
}

def make_story(script: dict) -> dict:
    title=script["title"]; d=script["lesson"]
    env,prop,person,question,setup,insight,cta=STORIES[title]
    if title=="Binary Search":
        beats=[dict(stage="hook",spoken=question,detail="1,000 books · just 10 checks?",rows=[["1","500","731","1000"]]),
               dict(stage="setup",spoken=setup,detail="Find book 731",rows=[["1","500","731","1000"]]),
               dict(stage="insight",spoken=insight,detail="Check the middle",rows=[["1","500","1000"]])]
        low,high=1,1000; target=731; i=0
        while low<=high:
            mid=(low+high)//2;i+=1
            direction="found" if mid==target else "higher" if mid<target else "lower"
            spoken=(f"Check {i}. The middle is {mid}. Keep the {direction} numbers." if i<4 else
                    f"Check {i}: {mid}. Go {direction}." if direction!="found" else "And there it is: seven thirty-one, on check ten!")
            beats.append(dict(stage="walk",spoken=spoken,detail=f"{mid} {'=' if direction=='found' else '<' if mid<target else '>'} {target} · {direction.upper()}",rows=[[str(low),str(mid),str(high)]],active=1,range=[low,mid,high],direction=direction))
            if mid==target:break
            if mid<target:low=mid+1
            else:high=mid-1
    else:
        raw=d.get("array",[])
        initial=[str(x) if str(x).strip() else "·" for x in raw]
        custom=CUSTOM_ROWS.get(title)
        beats=[dict(stage="hook",spoken=question,detail=question,rows=custom[0] if custom else [initial]),
               dict(stage="setup",spoken=setup,detail=env+" · the challenge",rows=custom[0] if custom else [initial]),
               dict(stage="insight",spoken=insight,detail=d["pattern"],rows=custom[0] if custom else [initial])]
        from src.teaching import LEGACY_STEPS
        for idx,step in enumerate(d["steps"]):
            words=step.get("spoken") or LEGACY_STEPS[title][idx]
            values=step.get("values")
            rows=custom[idx+1] if custom else [[str(x) if str(x).strip() else "·" for x in (values if values is not None else raw)]]
            if title=="Merge Sorted Array" and idx==0: rows.append(["2","4","6"])
            if title=="Pascal Triangle" and idx>0: rows.insert(0,[str(x) for x in d["steps"][idx-1]["values"]])
            active=step.get("i")
            beats.append(dict(stage="walk",spoken=words,detail=step["note"],rows=rows,active=active,match=step.get("match",[])))
    beats.append(dict(stage="result",spoken=CLOSE[title],detail=d["answer"],extra=d["complexity"],rows=beats[-1]["rows"]))
    beats.append(dict(stage="question",spoken=cta,detail=cta,rows=beats[-1]["rows"]))
    assert len(beats)>=5 and all(b["spoken"] and b["rows"] for b in beats)
    return dict(topic=title,environment=env,prop=prop,character=person,beats=beats,complexity=d["complexity"],answer=d["answer"])

def _run(*args):
    subprocess.run([str(x) for x in args],check=True)

def stamp(s):
    return f"{int(s//3600)}:{int(s//60)%60:02}:{s%60:05.2f}"

def write_captions(timeline, plan, path):
    """Word-group captions use measured TTS boundaries; fallback uses sentence timing."""
    import textwrap
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Title,DejaVu Sans,35,&H00FFFFFF,&H00FFFFFF,&H00201510,&H00201510,-1,0,0,0,100,100,0,0,3,9,0,8,35,35,65,1
Style: Note,DejaVu Sans,30,&H0048E0FF,&H00FFFFFF,&H00201510,&H00201510,-1,0,0,0,100,100,0,0,3,6,0,8,38,38,220,1
Style: Caption,DejaVu Sans,34,&H00FFFFFF,&H00FFFFFF,&H001A1C27,&H001A1C27,-1,0,0,0,100,100,0,0,1,3,1,2,40,40,214,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    lines=[]
    def line(a,b,style,value):
        if b<=a:return
        s=str(value).replace("{","(").replace("}",")").replace("\\","/").replace("\n",r"\N")
        lines.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},{style},,0,0,0,,{s}")
    def wrap(s,n):return "\n".join(textwrap.wrap(str(s),width=n,break_long_words=True))
    for beat in timeline:
        a,b=beat["start"],beat["end"]
        if beat["stage"]=="hook":title=beat["detail"]
        elif beat["stage"]=="setup":title=plan["environment"].upper()
        elif beat["stage"]=="insight":title="THE SMARTER APPROACH"
        elif beat["stage"]=="walk":title="FOLLOW THE EXAMPLE"
        elif beat["stage"]=="result":title=plan["topic"].upper()
        else:title="YOUR TURN"
        line(a,b,"Title",wrap(title,32))
        if beat["stage"]=="result":line(a,b,"Note",wrap(str(beat["detail"])+" | "+str(beat["extra"]),36))
        elif beat["stage"] in ("walk","question"):line(a,b,"Note",wrap(beat["detail"],36))
        words=beat["words"]
        if beat.get("caption_mode")=="sentence":
            split=[]
            for start,end,sentence in words:
                tokens=sentence.split()
                for i in range(0,len(tokens),5):
                    split.append((start+(end-start)*i/len(tokens),start+(end-start)*min(i+5,len(tokens))/len(tokens)," ".join(tokens[i:i+5])))
            for start,end,phrase in split:line(start,end,"Caption",wrap(phrase,32))
            continue
        for i in range(0,len(words),5):
            group=words[i:i+5]
            # Piper provides sentence boundaries, rather than guessed word times.
            line(group[0][0],min(b,group[-1][1]+.1),"Caption",wrap(" ".join(w[2] for w in group),32))
    path.write_text(header+"\n".join(lines)+"\n",encoding="utf-8")

def build_render_plan(plan, timeline, work, fps=6):
    frames=0; shots=[]
    for beat in timeline:
        end=max(frames+1,round(beat["end"]*fps))
        shots.append(dict(beat,first=frames+1,last=end))
        frames=end
    return dict(plan,beats=shots,fps=fps,output=str(work/"frames"),frames=frames)

def render_story(script,destination,work,synthesize):
    from src.teaching import render_teaching_voice
    plan=make_story(script)
    timeline,_,total=asyncio.run(render_teaching_voice(plan["beats"],work,synthesize,engine=os.getenv("DSA_VOICE_ENGINE","auto")))
    script["voice_engine"]=timeline[0]["voice_engine"]
    if script["voice_engine"]=="piper" and os.getenv("DSA_VOICE_ENGINE","auto")=="auto": os.environ["DSA_VOICE_ENGINE"]="piper"
    script["narration"]=" ".join(b["spoken"] for b in timeline)
    script["story"]={**plan,"beats":timeline}
    script["duration_seconds"]=total
    frames=work/"frames";frames.mkdir()
    props=work/"story.json";props.write_text(json.dumps(build_render_plan(plan,timeline,work)))
    renderer=Path(__file__).with_name("story_blender.py").resolve()
    _run("blender","-b","-t",os.getenv("BLENDER_THREADS","4"),"-P",renderer,"--",props)
    count=len(list(frames.glob("frame_*.png")))
    if count!=json.loads(props.read_text())["frames"]:raise RuntimeError(f"Missing rendered frames: {count}")
    captions=work/"captions.ass";write_captions(timeline,plan,captions)
    raw=work/"visual.mp4"
    # Scene-cut aware interpolation; never blend two different camera cuts.
    _run("ffmpeg","-nostdin","-loglevel","error","-y","-framerate","6","-i",frames/"frame_%04d.png",
         "-vf",f"minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:scd=fdiff:scd_threshold=8,tpad=stop_mode=clone:stop_duration=0.5,scale=720:1280:flags=lanczos,ass={captions}",
         "-t",f"{total:.3f}","-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p",raw)
    from base64 import b64decode
    assets=Path(__file__).resolve().parents[1]/"assets"
    music=work/"story_music.ogg"
    music.write_bytes(b64decode((assets/"story_music.ogg.b64").read_text()))
    fx=work/"story_fx.ogg"
    fx.write_bytes(b64decode((assets/"story_fx.ogg.b64").read_text()))
    import array, wave
    rate=24000
    data=array.array("h",subprocess.check_output(["ffmpeg","-loglevel","error","-i",str(fx),"-ar",str(rate),"-ac","1","-f","s16le","-"]))
    mix=array.array("h",[0])*round(total*rate)
    for beat in timeline:
        if beat["stage"] not in ("setup","walk","result"):continue
        a,b=(6.45,7.8) if beat["stage"]=="result" else (3,3.9) if beat["stage"]=="setup" else (.9,1.5)
        sample=data[round(a*rate):round(b*rate)]
        peak=max((abs(x) for x in sample),default=1) or 1
        offset=round(beat["start"]*rate)
        for i,v in enumerate(sample):
            if offset+i>=len(mix):break
            gain=min(1,i/480,(len(sample)-i)/480)
            mix[offset+i]=int(v/peak*1800*gain)
    foley=work/"foley.wav"
    with wave.open(str(foley),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"));f.writeframes(mix.tobytes())
    _run("ffmpeg","-nostdin","-loglevel","error","-y","-i",raw,"-i",work/"voice.wav","-stream_loop","-1","-i",music,"-i",foley,
         "-filter_complex",f"[1:a]loudnorm=I=-16:TP=-2:LRA=8[n];[2:a]atrim=0:{total:.3f},loudnorm=I=-29:TP=-8:LRA=9,afade=t=out:st={max(0,total-1):.3f}:d=1[m];[n][m][3:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.88[a]",
         "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-t",f"{total:.3f}","-movflags","+faststart",destination)
