"""Original, executable DSA lessons inspired by the topic sequence of a study tracker.
All examples and explanations are authored here; no external notes are embedded.
"""
from copy import deepcopy
from inspect import getsourcelines
import sys
from types import CodeType

def merge_sorted(a, b, m):
    i, j, k = m - 1, len(b) - 1, len(a) - 1
    while j >= 0:
        if i >= 0 and a[i] > b[j]:
            a[k] = a[i]
            i -= 1
        else:
            a[k] = b[j]
            j -= 1
        k -= 1
    return a

def remove_element(a, target):
    write = 0
    for x in a:
        if x != target:
            a[write] = x
            write += 1
    return write

def remove_duplicates(a):
    write = 0
    for x in a:
        if write == 0 or x != a[write - 1]:
            a[write] = x
            write += 1
    return write

def majority_element(a):
    candidate, votes = None, 0
    for x in a:
        if votes == 0:
            candidate = x
        votes += 1 if x == candidate else -1
    return candidate

def rotate_array(a, k):
    if not a:
        return a
    k %= len(a)
    def reverse(l, r):
        while l < r:
            a[l], a[r] = a[r], a[l]
            l, r = l + 1, r - 1
    reverse(0, len(a) - 1)
    reverse(0, k - 1)
    reverse(k, len(a) - 1)
    return a

def length_last_word(s):
    i, count = len(s) - 1, 0
    while i >= 0 and s[i] == " ":
        i -= 1
    while i >= 0 and s[i] != " ":
        count += 1
        i -= 1
    return count

def common_prefix(a):
    if not a:
        return ""
    for i, ch in enumerate(a[0]):
        for word in a:
            if i == len(word) or word[i] != ch:
                return a[0][:i]
    return a[0]

def roman_to_integer(s):
    value = dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)
    total = 0
    for i, ch in enumerate(s):
        x = value[ch]
        if i + 1 < len(s) and x < value[s[i + 1]]:
            total -= x
        else:
            total += x
    return total

def gas_station(gas, cost):
    start = tank = total = 0
    for i in range(len(gas)):
        diff = gas[i] - cost[i]
        total += diff
        tank += diff
        if tank < 0:
            start, tank = i + 1, 0
    return start if total >= 0 else -1


def integer_to_roman(n):
    pairs = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),
             (100,"C"),(90,"XC"),(50,"L"),(40,"XL"),
             (10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
    parts = []
    for value, symbol in pairs:
        count, n = divmod(n, value)
        parts.append(symbol * count)
    return "".join(parts)

def excel_column(n):
    chars = []
    while n:
        n, r = divmod(n - 1, 26)
        chars.append(chr(65 + r))
    return "".join(reversed(chars))

def pascal_triangle(n):
    rows = []
    for i in range(n):
        row = [1] * (i + 1)
        for j in range(1, i):
            row[j] = rows[i-1][j-1] + rows[i-1][j]
        rows.append(row)
    return rows

def subsets(a):
    out = [[]]
    for x in a:
        out += [s + [x] for s in out]
    return out

def generate_parentheses(n):
    out = []
    def dfs(s, opened, closed):
        if len(s) == 2 * n:
            out.append(s)
            return
        if opened < n:
            dfs(s + "(", opened + 1, closed)
        if closed < opened:
            dfs(s + ")", opened, closed + 1)
    dfs("", 0, 0)
    return out

def permutations(a):
    out = []
    def dfs(i):
        if i == len(a):
            out.append(a[:])
            return
        for j in range(i, len(a)):
            a[i], a[j] = a[j], a[i]
            dfs(i + 1)
            a[i], a[j] = a[j], a[i]
    dfs(0)
    return out

def binary_search(a, target):
    low, high = 0, len(a) - 1
    while low <= high:
        mid = (low + high) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def step(note, spoken, values=None, active=None):
    return dict(note=note, spoken=spoken, values=values, i=active)

def lesson(fn, args, answer, title, pattern, visual, goal, brute, brute_cost, insight, steps, complexity, result_text, code_note, category, extra=None, valid_prefix=None):
    return dict(fn=fn, args=args, expected=answer, title=title, pattern=pattern, array=visual,
                goal=goal, brute=brute, brute_cost=brute_cost, insight=insight, steps=steps,
                complexity=complexity, answer=result_text, code_note=code_note,
                category=category, secondary=extra, valid_prefix=valid_prefix)

CATALOG = {
    "Merge Sorted Array": lesson(merge_sorted, [[1,3,5,0,0,0],[2,4,6],3], [1,2,3,4,5,6],
        "Merge Sorted Array", "Two pointers from the end", [1,3,5,0,0,0],
        "Merge two sorted arrays into the first array.",
        "Copy the valid values, append the second array and sort.", "O((m+n) log(m+n)) time",
        "The largest remaining value belongs at the last free position. Fill backwards so unread values are not overwritten.",
        [step("Write 6 at index 5", "Compare five and six. Six goes into the last slot.", [1,3,5,0,0,6],5),
         step("Write 5 at index 4", "Now compare five and four. Five goes next.", [1,3,5,0,5,6],4),
         step("Write 4 at index 3", "Four beats three, so write four at index three.", [1,3,5,4,5,6],3),
         step("Finish remaining values", "Then place three, two and one. The array is sorted.", [1,2,3,4,5,6])],
        "Time O(m+n) · Extra space O(1)", "[1, 2, 3, 4, 5, 6]", "The three pointers track both unread ends and the next free slot.", "Arrays", extra=[2,4,6]),
    "Remove Element": lesson(remove_element, [[3,2,2,3],3], 2,
        "Remove Element", "Read and write pointers", [3,2,2,3],
        "Remove all 3s in place. Return how many items remain.",
        "Build a separate list of all values except the target.", "O(n) time · O(n) space",
        "Read each item. Write only the ones we want to keep. The write pointer is also our answer.",
        [step("Skip 3", "The first three matches the target, so skip it.", [3,2,2,3],0),
         step("Keep 2 at index 0", "Two is allowed. Move it to the first position.", [2,2,2,3],0),
         step("Keep 2 at index 1", "Keep the next two as well. The write pointer becomes two.", [2,2,2,3],1),
         step("Skip final 3; return 2", "Skip the last three. Only the first two positions matter.", [2,2,2,3])],
        "Time O(n) · Extra space O(1)", "k = 2; prefix [2, 2]", "Return the write count, not a new array. The suffix is irrelevant.", "Arrays", valid_prefix=[2,2]),
    "Remove Duplicates from Sorted Array": lesson(remove_duplicates, [[1,1,2,2,3]], 3,
        "Remove Duplicates from Sorted Array", "Read and write pointers", [1,1,2,2,3],
        "Keep each unique value once, in the original sorted order.",
        "Collect unique values in a separate list or set.", "O(n) time · O(n) space",
        "Duplicates are adjacent in a sorted array. Compare each value to the last value we kept.",
        [step("Keep the first 1", "Keep the first one. The write count is one.", [1,1,2,2,3],0),
         step("Skip repeated 1", "The second one equals the last kept value, so skip it.", [1,1,2,2,3],1),
         step("Keep 2; skip its duplicate", "Two is new. Write it into position one, then skip the next two.", [1,2,2,2,3],1),
         step("Keep 3; return 3", "Three is new, so write it at position two. Our unique prefix has length three.", [1,2,3,2,3],2)],
        "Time O(n) · Extra space O(1)", "k = 3; prefix [1, 2, 3]", "The last kept value lives at write minus one. Advance write only when a value is new.", "Arrays", valid_prefix=[1,2,3]),
    "Majority Element": lesson(majority_element, [[2,2,1,1,2]], 2,
        "Majority Element", "Boyer–Moore voting", [2,2,1,1,2],
        "Find the value appearing more than half the time; a majority is guaranteed.",
        "Count occurrences of every value using a map.", "O(n) time · O(n) space",
        "Pair off different values. A true majority cannot be completely cancelled by other values.",
        [step("Candidate 2; votes 1", "Start with two and one vote.", None,0),
         step("Candidate 2; votes 2", "The second two adds another vote.", None,1),
         step("Candidate 2; votes 0", "Two ones cancel the two votes.", None,3),
         step("Candidate 2; votes 1", "With zero votes we can choose a new candidate. The last two wins.", None,4)],
        "Time O(n) · Extra space O(1)", "2", "Reset the candidate at zero votes. Add for a match, subtract for a mismatch.", "Arrays"),
    "Rotate Array": lesson(rotate_array, [[1,2,3,4,5],2], [4,5,1,2,3],
        "Rotate Array", "Three reversals", [1,2,3,4,5],
        "Rotate the array right by two positions, in place.",
        "Shift all elements right by one, then repeat k times.", "O(nk) time · O(1) space",
        "Reverse the whole array. Then reverse the first k elements and the remaining elements separately.",
        [step("Reverse everything", "First reverse everything. Five and four move to the front, but their order is wrong.", [5,4,3,2,1]),
         step("Reverse first two", "Reverse the first two values. Four and five now have the right order.", [4,5,3,2,1]),
         step("Reverse the remaining three", "Reverse the last three values. The rotation is complete.", [4,5,1,2,3])],
        "Time O(n) · Extra space O(1)", "[4, 5, 1, 2, 3]", "Reduce k modulo the length, then reverse each range by swapping its outer elements.", "Arrays"),
    "Length of Last Word": lesson(length_last_word, ["hi you  "], 3,
        "Length of Last Word", "Backward scan", list("hi you  "),
        "Find the length of the final word, ignoring trailing spaces.",
        "Split the entire string into words, then choose the last word.", "O(n) time · O(n) space",
        "Scan backward. Skip trailing spaces, then count characters until the next space or the start.",
        [step("Skip trailing spaces", "Start at the end. Skip both trailing spaces.", None,7),
         step("Count u, o, y", "Count u, o and y as we move left.", None,3),
         step("Stop at the space", "The next character is a space, so stop. We counted three letters.", None,2)],
        "Time O(n) · Extra space O(1)", "3", "The first loop skips spaces. The second loop counts the last word.", "Strings"),
    "Longest Common Prefix": lesson(common_prefix, [["flower","flow","flight"]], "fl",
        "Longest Common Prefix", "Character-by-character scanning", ["flower","flow","flight"],
        "Find the longest starting text shared by every string.",
        "Generate prefixes and repeatedly test whether every word starts with each candidate.", "Up to O(nL²) time",
        "Compare the same character position across all words. Stop at the first mismatch or missing character.",
        [step("Position 0: f", "At position zero, every word starts with f.", None),
         step("Position 1: l", "At position one, every word has l.", None),
         step("Position 2: o vs i", "At position two, flight has i instead of o. Stop there.", None)],
        "Time O(nL) · Extra space O(1) excluding output", "fl", "Check each word length before indexing it. Return the prefix before the first mismatch.", "Strings"),
    "Roman to Integer": lesson(roman_to_integer, ["XIV"], 14,
        "Roman to Integer", "Look ahead", list("XIV"),
        "Convert a valid Roman numeral into an integer.",
        "Handle each subtractive pair separately, then sum the remaining symbols.", "O(n) time · fixed lookup",
        "A symbol is subtracted only when the next symbol is larger. Otherwise add its value.",
        [step("X = 10; add", "X is ten. The next value is one, so add ten.", None,0),
         step("I = 1; subtract", "I is one. V is five, so subtract one. The running total is nine.", None,1),
         step("V = 5; add", "V is the final symbol. Add five to get fourteen.", None,2)],
        "Time O(n) · Extra space O(1)", "14", "Look one position ahead only if it exists, and then add or subtract the current value.", "Strings"),
    "Gas Station": lesson(gas_station, [[1,2,3,4],[2,3,1,4]], 2,
        "Gas Station", "Greedy restart", [1,2,3,4],
        "Find a station from which we can complete the circular route.",
        "Start at each station and simulate the full circuit.", "O(n²) time",
        "If the tank becomes negative, no station between our current start and this failure can work. Try the next station.",
        [step("Station 0: tank -1; start 1", "At station zero, we gain one but spend two. Restart at station one.", None,0),
         step("Station 1: tank -1; start 2", "Station one also loses one. Restart at station two.", None,1),
         step("Station 2: tank 2", "At station two, three minus one gives a tank of two.", None,2),
         step("Station 3: tank 2; total 0", "At station three, gain and cost cancel. Total gas equals total cost, so station two works.", None,3)],
        "Time O(n) · Extra space O(1)", "Start index 2", "Track both total surplus and the current tank. Return minus one if the total is negative.", "Greedy", extra=[2,3,1,4]),

    "Integer to Roman": lesson(integer_to_roman, [49], "XLIX",
        "Integer to Roman", "Greedy decomposition", [49],
        "Convert the integer 49 into a valid Roman numeral.",
        "Repeatedly subtract values, with special handling for subtractive forms.", "Bounded by the numeral length",
        "Include subtractive symbols like XL and IX in a descending list. Always take the largest value that fits.",
        [step("49 = 40 + 9; take XL", "Forty is the largest listed value that fits. Write XL and leave nine."),
         step("9 = 9; take IX", "Nine maps to IX. Write it and leave zero."),
         step("Join XL and IX", "Join the two symbols to get XLIX.")],
        "Time O(L) · Fixed lookup; O(L) output", "XLIX", "Divmod returns how often a symbol fits and the remainder. Values are already ordered.", "Strings"),
    "Excel Column Title": lesson(excel_column, [28], "AB",
        "Excel Column Title", "One-indexed base 26", [28],
        "Convert a positive column number into an Excel-style label.",
        "Count labels one at a time until reaching the requested column.", "O(n log n) time",
        "Excel starts with A at one rather than zero. Subtract one before each division by twenty-six.",
        [step("28 - 1 = 27; remainder 1", "Subtract one from twenty-eight. Dividing by twenty-six gives quotient one, remainder one. Remainder one means B."),
         step("1 - 1 = 0; remainder 0", "Repeat with quotient one. Now the remainder is zero, which means A."),
         step("Reverse B, A → AB", "The letters came out backwards. Reverse them to get AB.")],
        "Time O(log n) · O(log n) output", "AB", "Collect letters in reverse order and then join them from the end.", "Math"),
    "Pascal Triangle": lesson(pascal_triangle, [4], [[1],[1,1],[1,2,1],[1,3,3,1]],
        "Pascal Triangle", "Build from the previous row", [4],
        "Generate the first four rows of Pascal's triangle.",
        "Compute every entry using factorials and combinations.", "More repeated arithmetic",
        "The outer entries are always one. Every interior entry is the sum of the two entries above it.",
        [step("Row 1: [1]", "Start with a single one.", [1]),
         step("Row 2: [1, 1]", "The second row contains two boundary ones.", [1,1]),
         step("Row 3: [1, 2, 1]", "The interior value is one plus one, which makes two.", [1,2,1]),
         step("Row 4: [1, 3, 3, 1]", "Add adjacent values from the previous row. One plus two and two plus one both give three.", [1,3,3,1])],
        "Time O(n²) · Space O(n²) including output", "[1], [1,1], [1,2,1], [1,3,3,1]", "Build one row at a time. The previous row already contains the values we need.", "Math"),
    "Generate Subsets": lesson(subsets, [[1,2]], [[],[1],[2],[1,2]],
        "Generate Subsets", "Include or exclude", [1,2],
        "Generate every subset of distinct input values, including the empty subset.",
        "Try every possible choice of include or exclude for each element.", "2^n subsets",
        "Start with the empty subset. For each new element, copy each existing subset and append that element to the copy.",
        [step("Start: [[]]", "Start with the empty subset."),
         step("Add 1: [], [1]", "Keep the empty subset and create a copy containing one."),
         step("Add 2: [], [1], [2], [1,2]", "Keep both existing subsets. Copy each one and append two.")],
        "Time O(n·2ⁿ) · Space O(n·2ⁿ) output", "[[], [1], [2], [1,2]]", "Each iteration doubles the number of subsets. Existing subsets are retained.", "Backtracking"),
    "Generate Parentheses": lesson(generate_parentheses, [2], ["(())","()()"],
        "Generate Parentheses", "Prune invalid branches", [2],
        "Generate every valid sequence with two pairs of parentheses.",
        "Generate all length-four strings of opening and closing brackets, then validate them.", "O(n·4ⁿ) time",
        "Only open if fewer than n pairs have been opened. Only close if there is an unmatched opening bracket.",
        [step("Open first: (", "Every valid sequence starts with an opening bracket."),
         step("Open again: ((", "We can open once more, then close twice to form the nested result."),
         step("Or close first: ()", "Backtrack to the first bracket and close it. Open the second pair and close it."),
         step("Two valid sequences", "Both branches produce balanced sequences. No invalid prefix was explored.")],
        "Time O(n·Cₙ) · O(n) stack excluding output", "(()) and ()()", "Depth-first search builds only valid prefixes. C n is the nth Catalan number.", "Backtracking"),
    "Permutations": lesson(permutations, [[1,2,3]], [[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,2,1],[3,1,2]],
        "Permutations", "Swap, recurse, restore", [1,2,3],
        "Generate every ordering of three distinct values.",
        "Generate every length-n sequence, then reject repeats and missing values.", "O(n·nⁿ) time",
        "Choose each remaining value for the current index. Recurse on the rest, then undo the swap before trying the next choice.",
        [step("Fix 1: [1,2,3], [1,3,2]", "First fix one. There are two ways to arrange the remaining values.", [1,2,3],0),
         step("Fix 2: [2,1,3], [2,3,1]", "Restore the original order and fix two next. Again there are two possibilities.", [2,1,3],0),
         step("Fix 3: [3,2,1], [3,1,2]", "Finally fix three and explore the two remaining orderings. That gives six permutations.", [3,2,1],0)],
        "Time O(n·n!) · O(n) stack excluding output", "6 permutations", "At each depth, swap into the fixed index, recurse, and swap back.", "Backtracking"),
    "Binary Search": lesson(binary_search, [list(range(1,1001)),731], 730,
        "Binary Search", "Halve a sorted range", [1,500,731,1000],
        "Find book 731 among 1,000 sorted books; return its index.",
        "Check each book one at a time.", "O(n) time",
        "Check the middle. Sorted order lets us discard the half that cannot contain the target.",
        [step("500 < 731", "The middle book is five hundred. Keep higher numbers."),
         step("750 > 731", "The next middle is seven hundred fifty. Keep lower numbers."),
         step("Continue halving", "Repeat until we find seven hundred thirty-one at index seven hundred thirty.")],
        "Time O(log n) · Extra space O(1)", "Book 731 · index 730", "Move low or high beyond the inspected midpoint.", "Search"),

}

def build_script(topic):
    spec=CATALOG[topic]
    fn=spec["fn"]
    args=deepcopy(spec["args"])
    source, first=getsourcelines(fn)
    events=[]
    def nested_codes(code):
        return {code}.union(*(nested_codes(x) for x in code.co_consts if isinstance(x,CodeType)))
    allowed_codes=nested_codes(fn.__code__)
    def trace(frame,event,arg):
        if frame.f_code not in allowed_codes:
            return None
        if event in ("line","return"):
            events.append({"line":frame.f_lineno-first,"result":str(arg) if event=="return" else None})
        return trace
    previous=sys.gettrace()
    try:
        sys.settrace(trace)
        result=fn(*args)
    finally:
        sys.settrace(previous)
    assert result==spec["expected"], (topic,result)
    if spec["valid_prefix"] is not None:
        assert args[0][:result]==spec["valid_prefix"], topic
    d={k:deepcopy(v) for k,v in spec.items() if k not in ("fn","args","expected","valid_prefix")}
    d["code"]="".join(source).rstrip()
    d["trace"]=events
    cost_speech = {
        "Merge Sorted Array": ("Sorting adds a logarithmic factor.", "We read each element at most once, with constant extra space."),
        "Remove Element": ("That is linear time, but the new list needs linear memory.", "One pass gives linear time and constant extra space."),
        "Remove Duplicates from Sorted Array": ("That is linear time and can use linear extra memory.", "One pass gives linear time and constant extra space."),
        "Majority Element": ("The map takes linear extra memory.", "One pass and only two variables gives linear time and constant extra space."),
        "Rotate Array": ("Every shift touches the whole array, so the work grows with both length and rotation count.", "Three reversals still take linear time and constant extra space."),
        "Length of Last Word": ("Splitting allocates extra strings.", "We scan at most the whole string and use constant extra space."),
        "Longest Common Prefix": ("Repeated prefix comparisons can repeat work.", "We compare at most every character of every word up to the first mismatch. Extra storage is constant apart from the returned prefix."),
        "Roman to Integer": ("Both approaches can be linear; look-ahead avoids special-case branches.", "We read each symbol once and use a fixed-size lookup table."),
        "Gas Station": ("Trying all starts can take quadratic time.", "The greedy scan takes linear time and constant extra space."),
        "Integer to Roman": ("A repeated subtraction solution needs special cases.", "We use a fixed-size table. Work and output grow with the Roman numeral length."),
        "Excel Column Title": ("Counting all labels is unnecessary work.", "Repeated division shrinks the number by a factor of twenty-six, so time and output length grow logarithmically."),
        "Pascal Triangle": ("Calculating every combination independently repeats arithmetic.", "There are quadratically many entries, so time and output space are quadratic."),
        "Generate Subsets": ("There are two choices per input element.", "We must return two to the power of n subsets. Including the elements in each subset, time and output space are n times two to the power of n."),
        "Generate Parentheses": ("Most arbitrary bracket strings are invalid.", "We generate the Catalan number of valid outputs. Each has length twice n. The recursion depth is linear."),
        "Binary Search": ("Scanning all books can take linear time.", "Halving the sorted range takes logarithmic time and constant extra space."),
        "Permutations": ("Checking all possible sequences wastes work on invalid choices.", "There are n factorial outputs, each containing n elements. The recursion stack uses linear extra space."),
    }
    brute_speech, optimal_speech = cost_speech[topic]
    d["narration"]=[d["goal"], "A straightforward approach is to "+d["brute"][0].lower()+d["brute"][1:]+" "+brute_speech,
                    d["insight"], " ".join(x["spoken"] for x in d["steps"]), d["code_note"],
                    "The example is now solved. "+optimal_speech]
    titles=[topic,"First approach","Key insight","Walk through the example","Python solution","Answer & complexity"]
    return {"title":topic,"narration":" ".join(d["narration"]),"scenes":titles[:5],
            "caption":topic+" | "+d["pattern"]+" | "+d["complexity"],
            "tags":["#DSA","#Python","#CodingInterview"],"lesson":d,"lesson_titles":titles}
