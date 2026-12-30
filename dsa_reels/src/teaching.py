"""Verified, individually narrated teaching beats for the DSA curriculum."""
from __future__ import annotations
import asyncio
import json
import os
import subprocess
import wave
from pathlib import Path

# Concrete baseline, reason, two code anchors with explanations, and edge case.
GUIDE = {
"Binary Search": ("A linear scan can inspect all 1,000 books.", "Sorted order lets us eliminate half the remaining range each time.", "mid = (low + high) // 2", "Inspect the middle index of the current range.", "low = mid + 1", "Move beyond the midpoint when the target is larger. Otherwise move high left.", "An empty array or missing target returns minus one."),
"Two Sum": ("Check pairs: 3 + 2 = 5; 3 + 4 = 7; 2 + 4 = 6.", "We only need to know whether the missing number appeared earlier, not compare every pair. A dictionary stores its index.", "if t-x in seen", "Check the missing value before inserting the current number, so the same index cannot be used twice.", "seen[x]=i", "If the complement is missing, remember the current value and index for later.", "With [3, 3] and target 6, the second three finds the first. Return [0, 1]."),
"Contains Duplicate": ("Compare 1 with 2, then 3, then the final 1. The last comparison finds a repeat.", "A set answers whether a value has already appeared. We only need membership, not the index or count.", "if x in seen", "If membership is true, return immediately. There is no need to inspect later values.", "seen.add(x)", "Otherwise remember the new value. If the loop ends, there was no repeat.", "An empty array has no duplicate, so return false."),
"Best Time to Buy and Sell Stock": ("Try buying at 7 and selling at 1, 5, 3, 6 or 4. Repeat for every possible buying day.", "For any selling day, the best buying price is the cheapest one seen so far. We never need to revisit earlier prices.", "low=min(low,x)", "Update the cheapest price so far; it can only stay the same or decrease.", "best=max(best,x-low)", "Subtract the cheapest price from today's price and keep the biggest profit seen.", "When prices only fall, such as [7, 6, 4], return zero rather than a negative profit."),
"Merge Sorted Array": ("Copy 1, 3, 5 and append 2, 4, 6. Sorting all six values gives the result but repeats comparisons.", "The arrays are already sorted. Their largest values are at their unread ends. Filling from the back preserves all unread values in the first array.", "if i >= 0 and a[i] > b[j]", "Compare the two unread ends, but first check that the first array still has unread values.", "a[k] = b[j]", "Otherwise copy from the second array. Move the pointer for the value used, and move the destination left.", "If the first array has no valid values, copy the second array into its empty slots."),
"Remove Element": ("A separate list would keep the two twos and ignore both threes, but it allocates new storage.", "The write position is never ahead of the read position. We can overwrite consumed elements without destroying anything we still need.", "if x != target", "Only values different from the target belong in the valid prefix.", "a[write] = x", "Copy the kept value into the next free slot, then advance write. Return the count, not the whole array.", "If every value equals the target, write stays zero and the valid prefix is empty."),
"Remove Duplicates from Sorted Array": ("A separate list would collect 1, 2, 3. We can avoid allocating that list because equal values are adjacent.", "The last kept value is at write minus one. A new value differs from it, so we can compact the array in place.", "if write == 0 or x != a[write - 1]", "Keep the first item without reading an invalid previous slot; afterwards compare to the last kept value.", "a[write] = x", "Move each distinct value to the next free slot and increment the count.", "For an empty array, the loop never runs and the returned count is zero."),
"Majority Element": ("Counting 2 gives three occurrences and counting 1 gives two. A frequency map can find the answer.", "Cancel a pair of different values. Even after all possible cancellations, a guaranteed majority has more votes than all other values combined.", "if votes == 0", "A zero vote count means earlier values have cancelled out. Start with the current value.", "votes += 1 if x == candidate else -1", "Matching values increase the vote count; different values reduce it.", "A single item is its own majority. Without the guarantee, verify the candidate in a second pass."),
"Rotate Array": ("One right shift gives [5, 1, 2, 3, 4]. Another gives [4, 5, 1, 2, 3]. Each shift moves every item.", "The final two elements must move to the front as a block. Reversing the whole array swaps the blocks, and reversing each block restores its internal order.", "k %= len(a)", "Reduce rotations modulo the length, because a full revolution changes nothing.", "reverse(0, len(a) - 1)", "Reverse the whole array and then reverse both blocks to restore their original order.", "For [1, 2, 3] and k equal to 4, one effective rotation gives [3, 1, 2]."),
"Length of Last Word": ("Splitting the string creates the words hi and you, even though we only need the length of you.", "The answer is at the end. Start there, ignore trailing spaces, and count only the final word.", 'while i >= 0 and s[i] == " ":', "The first loop moves past trailing spaces without counting them.", 'while i >= 0 and s[i] != " ":', "The second loop counts letters until another space or the beginning of the string.", "An all-space string returns zero because the first loop reaches the beginning."),
"Longest Common Prefix": ("Try the prefix f, then fl, then flo. Each new candidate requires comparing words again.", "Every word must agree at every position in a shared prefix. Once one word differs, no longer shared prefix is possible.", "for i, ch in enumerate(a[0])", "Use the first word as the reference and compare the same position in each other word.", "if i == len(word) or word[i] != ch", "Check the length before indexing. At a mismatch, return the part before this position.", "If any word is empty, the common prefix is the empty string."),
"Roman to Integer": ("Recognize IV as four and X as ten, then add them. Handling every special pair separately needs more branches.", "A smaller symbol immediately before a larger symbol is subtractive. All other symbols contribute positively.", "if i + 1 < len(s) and x < value[s[i + 1]]", "Check that a next symbol exists and whether it has greater value.", "total -= x", "Subtract the current symbol only in that case. Otherwise add it.", "A single I has no next symbol, so it contributes one."),
"Gas Station": ("Try station zero, then one, then two, driving around the entire route for each candidate. This repeats work.", "If we reach a station with negative fuel, any later starting point within that failed stretch has no more fuel than we had. Skip them all.", "if tank < 0", "When the current attempt fails, reset its tank and start at the next station.", "return start if total >= 0 else -1", "The total decides whether a full circuit is possible at all; a negative total means no station works.", "With gas [2, 3, 4] and cost [3, 4, 3], the total is negative, so return minus one."),
"Integer to Roman": ("We could subtract 10 repeatedly for 49, but that would produce a nonstandard numeral. Subtractive pairs need special handling.", "Put every standard subtractive pair in the same descending value table. Always consume the largest value that fits.", "count, n = divmod(n, value)", "The quotient is how many times this symbol fits. The remainder becomes the next amount.", "parts.append(symbol * count)", "Append that symbol as many times as it fits, then join all the pieces.", "For 1994, the greedy pieces are M, CM, XC and IV."),
"Excel Column Title": ("Counting labels A through Z, then AA and AB, works for 28 but is wasteful for much larger numbers.", "Ordinary base twenty-six uses digits zero through twenty-five, but Excel starts with one. Subtract one before taking each remainder.", "n, r = divmod(n - 1, 26)", "The remainder is now a zero-based letter index. The quotient is the next number to convert.", "chars.append(chr(65 + r))", "Convert that remainder to a letter. Digits emerge right to left, so reverse them at the end.", "Column 26 is Z, while 27 is AA. The subtraction handles that boundary."),
"Pascal Triangle": ("Independent combination calculations repeatedly perform arithmetic that nearby entries already contain.", "Each interior number is the sum of the two numbers directly above it, while the two ends are always one.", "row = [1] * (i + 1)", "Allocate the next row with ones, which automatically handles both boundary values.", "row[j] = rows[i-1][j-1] + rows[i-1][j]", "Fill only interior positions from the adjacent entries in the previous row.", "With zero rows return an empty list. With one row return just [1] inside the result."),
"Generate Subsets": ("For two values there are four decisions: keep neither, keep only one, keep only two, or keep both.", "Every existing subset has exactly two versions after seeing a new value: one unchanged, and one containing that value.", "out = [[]]", "The empty subset is the starting point. It represents choosing nothing.", "out += [s + [x] for s in out]", "Copy every existing subset with the new element appended. Extend only after the copies have been constructed.", "An empty input still has one subset: the empty subset."),
"Generate Parentheses": ("Generating every four-character bracket string produces sixteen candidates, most of which must be discarded.", "A prefix becomes invalid the moment closing brackets outnumber openings. Avoid those branches instead of exploring them.", "if opened < n", "Only add an opening bracket if the allowed number of pairs has not been reached.", "if closed < opened", "Only close when an opening bracket is available. At length twice n, save the balanced result.", "With zero pairs, the only valid result is the empty string."),
"Permutations": ("Generating all length-three sequences permits repeats like [1, 1, 1]. Those are wasted candidates.", "Each position can take any remaining value. Swapping brings it into place, and restoring the swap makes the next branch independent.", "for j in range(i, len(a))", "Choose one of the remaining indices for the position we are currently fixing.", "dfs(i + 1)", "After the swap, recurse to fix the next position. Undo the swap when the recursive call returns.", "An empty input has one ordering: the empty list. The base case saves it."),
}

LEGACY_STEPS = {
"Two Sum": ["Three needs another three. The dictionary is empty, so remember three at index zero.", "Two needs four. Four has not appeared yet, so remember two at index one.", "Four needs two. The dictionary contains two at index one. We found indices one and two."],
"Contains Duplicate": ["The set starts empty. Add one.", "Two has not appeared. Add it, so the set contains one and two.", "Three is also new. Add it to the set.", "The final one is already in the set. Return true immediately."],
"Best Time to Buy and Sell Stock": ["Seven is our first price. The minimum is seven and the best profit is zero.", "One is cheaper. Update the minimum to one.", "Selling for five after buying for one gives four. Save this profit.", "Selling for three gives two. Keep our best of four.", "Selling for six gives five. This beats four, so update the best.", "Selling for four gives three. It cannot beat five, so the answer stays five."],
}

# Fine-grained state for the pointer lessons; each entry is a single visible action.
POINTER_STEPS = {
"Merge Sorted Array": [
("Compare 5 and 6 → write 6 at index 5","Five is at the end of the valid first array. Six is at the end of the second. Six is larger, so write it into slot five.",[1,3,5,0,0,6],5),
("Compare 5 and 4 → write 5 at index 4","Move the second pointer left to four. Five is now larger. Copy five to index four and move the first pointer left.",[1,3,5,0,5,6],4),
("Compare 3 and 4 → write 4 at index 3","Four is bigger than three. Put four into index three. The last three positions are now correct.",[1,3,5,4,5,6],3),
("Compare 3 and 2 → write 3 at index 2","Three is bigger than two. Copy three to index two, then move the first pointer left.",[1,3,3,4,5,6],2),
("Compare 1 and 2 → write 2 at index 1","Two is bigger than one. Copy two to index one. The second array is now exhausted. One is already in its correct place.",[1,2,3,4,5,6],1)],
"Remove Element": [
("Read 0: skip 3 · write = 0","At read index zero, three equals the target. Skip it. Write is still zero.",[3,2,2,3],0),
("Read 1: copy 2 to index 0 · write = 1","Read index one contains two. Copy it into slot zero, then advance write to one.",[2,2,2,3],0),
("Read 2: copy 2 to index 1 · write = 2","Read index two is also two. Keep it in slot one. Now the valid prefix contains two values.",[2,2,2,3],1),
("Read 3: skip 3 · return 2","The last value equals the target. Skip it. Only the first two slots matter; everything after them is ignored.",[2,2,2,3],3)],
"Remove Duplicates from Sorted Array": [
("Keep first 1 · write = 1","We have not kept any values yet, so keep the first one and move write to one.",[1,1,2,2,3],0),
("Skip second 1 · write = 1","The next one equals the last kept value. Do not write anything.",[1,1,2,2,3],1),
("Keep 2 at index 1 · write = 2","The first two differs from the last kept one. Copy two to index one and advance write.",[1,2,2,2,3],1),
("Skip second 2 · write = 2","The next two equals our last kept value at index one. Skip it without changing write.",[1,2,2,2,3],3),
("Keep 3 at index 2 · return 3","Three is different. Copy it to index two. Write becomes three, so the valid unique prefix is one, two, three.",[1,2,3,2,3],2)],
"Majority Element": [
("Read 2 · candidate 2 · votes 1","With no votes, choose two as the candidate and give it one vote.",[2,2,1,1,2],0),
("Read 2 · candidate 2 · votes 2","The next two matches. Increase votes to two.",[2,2,1,1,2],1),
("Read 1 · candidate 2 · votes 1","One differs from two, so cancel one vote.",[2,2,1,1,2],2),
("Read 1 · candidate 2 · votes 0","Another one differs. Cancel the remaining vote, leaving zero.",[2,2,1,1,2],3),
("Read 2 · candidate 2 · votes 1","At zero votes, choose the current two and give it one vote. Because a majority is guaranteed, two is the answer.",[2,2,1,1,2],4)]
}

def build_beats(script):
    topic = script["title"]
    d = script["lesson"]
    baseline, why, anchor1, code1, anchor2, code2, edge = GUIDE[topic]
    narration = d["narration"]
    beats = []
    def add(stage, title, spoken, **visual):
        beats.append(dict(stage=stage, title=title, spoken=spoken, **visual))
    goal = d.get("goal") or {"Two Sum":"Return the indices of two different values adding up to 6.", "Contains Duplicate":"Return whether any value appears twice.", "Best Time to Buy and Sell Stock":"Buy once, then sell later for the maximum profit."}[topic]
    add("problem", "What are we solving?", goal + " " + {"Two Sum":"The indices start at zero. The target is six.", "Merge Sorted Array":"The first array starts with three valid values, followed by three empty slots. The second array contains two, four, and six.", "Remove Element":"The target is three. The array has two threes and two twos.", "Rotate Array":"The original array contains one through five.", "Gas Station":"At each station, take its gas, then pay the corresponding cost to travel to the next station."}.get(topic, "Look at the example on screen. What should the output be?"), detail=goal, values=d["array"])
    add("baseline", "First, the simple approach", baseline, detail=d["brute"], example=baseline, extra=d.get("brute_cost", "O(n²) worst-case time"))
    add("insight", "Why the better approach works", why, detail=d["pattern"], example=d.get("insight",why))
    steps = [dict(note=n,spoken=s,values=v,i=j) for n,s,v,j in POINTER_STEPS[topic]] if topic in POINTER_STEPS else d["steps"]
    for i, step in enumerate(steps):
        spoken = step.get("spoken") or LEGACY_STEPS[topic][i]
        values = step.get("values")
        if values is None: values = d["array"]
        add("walk", f"Dry run · step {i+1} of {len(steps)}", spoken,
            detail=step["note"], values=values, active=step.get("i"),
            matches=step.get("match",[]),
            state_label="Current array" if step.get("values") is not None else "Example input")
    lines = d["code"].splitlines()
    for anchor, spoken in [(anchor1, code1),(anchor2,code2)]:
        indexes = [i for i,line in enumerate(lines) if anchor in line]
        if not indexes: raise ValueError(f"{topic}: missing code anchor {anchor}")
        add("code", "Read the Python solution", spoken, detail=spoken, highlight=indexes[0])
    add("edge", "Check an edge case", edge, detail=edge)
    add("result", "Result and pattern", "The example is solved. " + narration[-1].removeprefix("The example is now solved. ") + " Remember this pattern when you see a similar problem.", detail=d["answer"], extra=d["complexity"], example=d["pattern"])
    return beats

# The model chooses an optional tone-setting phrase from a closed set. It cannot
# rewrite any examples, algorithm claims, code or synchronization.
TRANSITIONS = ("", "Let's slow down.", "Here's the key idea.", "Notice what happens here.")
def polish_hook(beats, topic):
    if not os.getenv("GROQ_API_KEY"): return
    try:
        from groq import Groq
        result = Groq(api_key=os.environ["GROQ_API_KEY"], timeout=12, max_retries=0).chat.completions.create(
            model=os.getenv("GROQ_MODEL","openai/gpt-oss-20b"),
            messages=[{"role":"user","content":f"Choose the most natural teaching transition for the key insight of {topic}. Return only a digit: 0 no phrase, 1 Let's slow down, 2 Here's the key idea, 3 Notice what happens here."}],
            max_completion_tokens=128, temperature=0)
        choice = (result.choices[0].message.content or "").strip()
        if choice in ("1","2","3"):
            beat=next(b for b in beats if b["stage"]=="insight")
            beat["spoken"]=TRANSITIONS[int(choice)]+" "+beat["spoken"]
    except Exception as exc:
        print(f"Optional transition polish skipped: {type(exc).__name__}", flush=True)

async def _render_voice(beats, work: Path, synthesize, engine, retry_delay):
    """Measure each spoken beat independently, then assemble one continuous PCM track."""
    work.mkdir(exist_ok=True)
    rate=24000
    pause_frames=round(rate*.35)
    result, words = [], []
    cursor=0
    output=work/"voice.wav"
    with wave.open(str(output),"wb") as combined:
        combined.setparams((1,2,rate,0,"NONE","not compressed"))
        for index, beat in enumerate(beats):
            folder=work/f"beat_{index:02d}"
            folder.mkdir()
            mp3=folder/"voice.mp3"
            print(f"Voice {engine}: beat {index+1}/{len(beats)}", flush=True)
            attempts=2 if engine=="edge" else 1
            for attempt in range(attempts):
                try:
                    if engine=="edge":
                        await asyncio.wait_for(synthesize(beat["spoken"],mp3,folder/"captions.srt"),timeout=45)
                    else:
                        await synthesize(beat["spoken"],mp3,folder/"captions.srt")
                    subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",str(mp3),"-ar",str(rate),"-ac","1","-c:a","pcm_s16le",str(folder/"voice.wav")],check=True)
                    with wave.open(str(folder/"voice.wav"),"rb") as part:
                        frames=part.getnframes()
                        samples=part.readframes(frames)
                    if not frames: raise ValueError("Empty audio segment")
                    offsets=json.loads((folder/"words.json").read_text())
                    if not offsets: raise ValueError("Missing word timings")
                    break
                except Exception as exc:
                    print(f"{engine} beat {index+1} attempt {attempt+1} failed: {type(exc).__name__}",flush=True)
                    if attempt+1==attempts: raise
                    await asyncio.sleep(retry_delay)
            start=cursor/rate
            combined.writeframesraw(samples)
            cursor+=frames
            # Word boundary offsets are relative to this individual TTS request.
            captions=[(start+min(max(0,s),frames/rate),start+min(max(0,e),frames/rate),word) for s,e,word in offsets]
            words.extend(captions)
            combined.writeframesraw(b"\x00\x00"*pause_frames)
            cursor+=pause_frames
            result.append(dict(beat,start=start,end=cursor/rate,words=captions,voice_engine=engine,caption_mode="sentence" if engine=="piper" else "word"))
    return result, words, cursor/rate

async def render_teaching_voice(beats, work: Path, synthesize, fallback=None, *, engine="auto", retry_delay=5):
    """Keep one speaker per video, retry Edge briefly, then restart with local speech."""
    import shutil
    if engine not in ("auto","edge","piper"):
        raise ValueError(f"Unknown DSA voice engine: {engine}")
    if engine != "piper":
        try:
            result=await _render_voice(beats,work/"edge_audio",synthesize,"edge",retry_delay)
            shutil.copyfile(work/"edge_audio"/"voice.wav",work/"voice.wav")
            return result
        except Exception as exc:
            if engine=="edge": raise
            print(f"Edge unavailable ({type(exc).__name__}); restarting lesson with offline Piper.",flush=True)
    if fallback is None:
        from src.local_voice import piper_speech
        fallback=piper_speech
    result=await _render_voice(beats,work/"piper_audio",fallback,"piper",retry_delay)
    shutil.copyfile(work/"piper_audio"/"voice.wav",work/"voice.wav")
    return result
