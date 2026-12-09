# eval.py — scores the Constitution RAG against a small golden set.
# Imports answer() from main.py so it tests the REAL pipeline users hit.

from main import answer

golden = [
    {"q": "How many official languages does South Africa recognise?", "must_contain": "Sepedi"},
    {"q": "What does the Bill of Rights protect?", "must_contain": "dignity"},
    {"q": "How is the President of South Africa elected?", "must_contain": "National Assembly"},
    {"q": "What rights does an arrested person have?", "must_contain": "silent"},
    {"q": "What does the Constitution say about cryptocurrency?", "must_contain": "don't know"},
]

passed = 0
for item in golden:
    out = answer(item["q"])["answer"]            # answer() returns a dict now
    ok = item["must_contain"].lower() in out.lower()
    print(item["q"])
    print("   ->", "PASS" if ok else "FAIL", f'(looking for "{item["must_contain"]}")')
    if not ok:
        print("      got:", out[:160].replace("\n", " "))   # show what it said, for error analysis
    if ok:
        passed += 1

print(f"\nScore: {passed}/{len(golden)}")