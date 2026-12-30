"""Curated executable DSA lessons. Never execute LLM-generated code."""
def two_sum(a,t):
    seen={}
    for i,x in enumerate(a):
        if t-x in seen: return [seen[t-x],i]
        seen[x]=i
    return []

def duplicate(a):
    seen=set()
    for x in a:
        if x in seen: return True
        seen.add(x)
    return False

def max_profit(a):
    low=float("inf")
    best=0
    for x in a:
        low=min(low,x)
        best=max(best,x-low)
    return best

LESSONS={
 "Two Sum": dict(pattern="Hash map",array=[2,7,11,15],target=9,answer="[0, 1]",brute="Check every pair: O(n²)",complexity="Time O(n) · Space O(n)",code="seen = {}\nfor i, x in enumerate(a):\n    if target-x in seen:\n        return [seen[target-x], i]\n    seen[x] = i", narration=["Can you find two numbers that add up to nine without checking every pair? Return their indices, not the numbers.","The brute force approach checks each pair. That takes quadratic time in the worst case.","Instead, keep a hash map of numbers already visited. At index zero, store two. We need seven, but it is not in the map yet.","At index one, seven needs two. Two is already stored at index zero. Return zero and one.","In Python, check the complement before inserting the current number. This prevents using the same element twice.","The hash map pattern trades linear extra space for linear expected time."],steps=[{"i":0,"note":"Need 7 · store 2 → 0"},{"i":1,"note":"Need 2 · found index 0","match":[0,1]}]),
 "Contains Duplicate": dict(pattern="Hash set",array=[1,2,3,1],answer="True",brute="Compare every pair: O(n²)",complexity="Time O(n) · Space O(n)",code="seen = set()\nfor x in a:\n    if x in seen:\n        return True\n    seen.add(x)\nreturn False",narration=["Does this array contain any repeated number? Return true if any value occurs twice.","Brute force compares every pair, which takes quadratic time in the worst case.","Use a hash set instead. Visit one, two and three, adding each new value to the set.","The final one is already in the set. Return true immediately.","In Python, check membership before adding the value. If the loop finishes, return false.","This pattern gives expected linear time and linear extra space."],steps=[{"i":0,"note":"Set: {1}"},{"i":1,"note":"Set: {1, 2}"},{"i":2,"note":"Set: {1, 2, 3}"},{"i":3,"note":"1 already exists","match":[0,3]}]),
 "Best Time to Buy and Sell Stock": dict(pattern="Running minimum",array=[7,1,5,3,6,4],answer="5",brute="Try every buy/sell pair: O(n²)",complexity="Time O(n) · Space O(1)",code="low = float('inf')\nbest = 0\nfor price in prices:\n    low = min(low, price)\n    best = max(best, price-low)\nreturn best",narration=["What is the maximum profit from buying once and selling later? If no profit is possible, return zero.","Brute force tries every valid buy and sell pair, taking quadratic time.","Track the lowest price seen so far. Seven becomes the initial minimum, then one becomes the new minimum.","At five, profit is four. At three, profit is two. At six, profit improves to five. Four cannot improve it.","In Python, update the running minimum and the best profit on every iteration.","One pass is enough. Linear time, constant extra space, and the answer is five."],steps=[{"i":0,"note":"Minimum 7 · best 0"},{"i":1,"note":"Minimum 1 · best 0"},{"i":2,"note":"Profit 4 · best 4"},{"i":3,"note":"Profit 2 · best 4"},{"i":4,"note":"Profit 5 · best 5","match":[1,4]},{"i":5,"note":"Profit 3 · best 5"}])
}
def validate():
    assert two_sum([2,7,11,15],9)==[0,1]
    assert two_sum([3,3],6)==[0,1]
    assert two_sum([1],2)==[]
    assert duplicate([1,2,3,1]) and not duplicate([1,2,3]) and not duplicate([])
    assert max_profit([7,1,5,3,6,4])==5 and max_profit([7,6,4])==0 and max_profit([])==0

def execution_trace(topic,d):
    import sys
    fn={"Two Sum":two_sum,"Contains Duplicate":duplicate,"Best Time to Buy and Sell Stock":max_profit}[topic]
    import inspect
    source,first=inspect.getsourcelines(fn)
    d["code"]="".join(source).rstrip()
    events=[]
    def trace(frame,event,arg):
        if frame.f_code is not fn.__code__: return None
        if event in ("line","return"):
            v=frame.f_locals
            state=v.get("seen",{})
            state=[f"{k} → {val}" for k,val in state.items()] if isinstance(state,dict) else sorted(state)
            idx=v.get("i")
            if idx is None and "x" in v:
                # Track loop position from the actual loop-body line, including duplicates.
                idx=sum(e["line"]==2 for e in events)-1 if topic=="Contains Duplicate" else sum(e["line"]==4 for e in events)-1
                if event=="line" and frame.f_lineno-first==(2 if topic=="Contains Duplicate" else 4): idx+=1
            variables={k:str(v[k]) for k in ("i","x","low","best") if k in v}
            if topic=="Two Sum" and "x" in v: variables["need"]=str(v["t"]-v["x"])
            events.append({"line":frame.f_lineno-first,"i":idx,"state":state,"variables":variables,"result":str(arg) if event=="return" else None})
        return trace
    previous=sys.gettrace()
    try:
        sys.settrace(trace)
        result=fn(d["array"],d["target"]) if topic=="Two Sum" else fn(d["array"])
    finally:
        sys.settrace(previous)
    assert str(result)==d["answer"]
    return events

from src.dsa_catalog import CATALOG, build_script
LESSONS.update(CATALOG)

def lesson_script(topic):
    if topic in CATALOG:
        return build_script(topic)
    validate()
    import copy
    d=copy.deepcopy(LESSONS[topic])
    if topic=="Two Sum":
        d.update(array=[3,2,4,8],target=6,answer="[1, 2]",steps=[{"i":0,"note":"Need 3 · store 3"},{"i":1,"note":"Need 4 · store 2"},{"i":2,"note":"Need 2 · found index 1","match":[1,2]}],narration=["Can you find two different elements that add up to six? Return their indices, not the values. Here is our array.","Brute force checks pairs. Three plus two is five, three plus four is seven, and three plus eight is eleven. Two plus four gives six. Worst case time is quadratic.","Instead use a hash map. For each number, subtract it from the target to find the complement. Search the map before inserting the current number.","Three needs three, but the map is empty. Store three. Two needs four, so store two. Four needs two, which is already at index one. Return indices one and two.","Watch the Python execution. The highlighted line and variables come from the running solution. Checking before insertion prevents using the same element twice.","Expected linear time and linear extra space. Remember this pattern whenever you need to find a matching complement."])
    a=d["array"]
    pairs=[]
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            hit=(a[i]+a[j]==d.get("target")) if topic=="Two Sum" else (a[i]==a[j]) if topic=="Contains Duplicate" else False
            note=f"{a[i]} + {a[j]} = {a[i]+a[j]}" if topic=="Two Sum" else f"{a[i]} == {a[j]}? {hit}" if topic=="Contains Duplicate" else f"Profit = {a[j]-a[i]}"
            pairs.append({"i":i,"j":j,"note":note,"hit":hit})
            if hit: break
        if pairs and pairs[-1]["hit"]: break
    d["pairs"]=pairs
    d["trace"]=execution_trace(topic,d)
    if topic!="Two Sum":
        d["narration"][4]+=" Watch the executing line and the actual values of the variables. The stored state updates as the algorithm runs."
    titles=[topic,"Brute force","Optimal approach","Dry run","Python execution","Complexity"]
    return {"title":topic,"narration":" ".join(d["narration"]),"scenes":titles[:5],"caption":topic+" | "+d["pattern"]+" | "+d["complexity"],"tags":["#DSA","#Python","#CodingInterview"],"lesson":d,"lesson_titles":titles}
