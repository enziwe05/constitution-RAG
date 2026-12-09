# Ask the Constitution

A question-and-answer app for the South African Constitution. You ask a question in plain English and it answers using only what the Constitution actually says, and shows you the page it got the answer from. If something isn't in the Constitution, it tells you it doesn't know instead of making it up.

Live demo: _add your link here once it's deployed_

## What you can do with it

- Ask a question and get an answer based only on the Constitution.
- See the page the answer came from, so you can check it yourself.
- Ask something the Constitution doesn't cover and watch it say "I don't know" instead of guessing.

## How it works, step by step

When you ask a question, the app:

1. Turns your question into numbers that capture its meaning, then finds the parts of the Constitution whose meaning is closest. **FastEmbed** is the tool that turns text into those numbers, and **Chroma** is where the numbers are stored and searched.
2. Also does a plain word search, so if your exact words are in the Constitution, those parts get found too. That word search is **BM25**. I added stemming to it (chopping words down to their root) so that "elected", "election" and "elect" all count as the same word.
3. Combines the results of both searches, keeps the best parts, and hands them to **Claude** (the AI that writes the answer) with a strict instruction: answer using only these parts, and if the answer isn't in them, say you don't know.
4. Sends the answer and its page numbers back to the web page. **FastAPI** is the tool that turns my Python code into something a web page can talk to.

## Why I built it this way

- **I switched the text-to-numbers tool to FastEmbed.** My first tool (sentence-transformers) pulled in a massive library called torch, about 2 GB, too big for a free server. FastEmbed does the same job at a fraction of the size. I checked the answers came out identical before I trusted the switch.
- **I used both searches together (meaning and words).** On its own, the meaning search missed questions where the key word was unusual. The word search caught those. Each one covers the other's blind spot.
- **I made it refuse to guess.** Claude is only allowed to answer from the parts it was handed. If the answer isn't there, it says so. I'd rather it admit it doesn't know than invent something.
- **I used the Constitution as the sample document** because it's public, anyone can check the answers against it, and it doesn't expose anyone's private data.

## How I tested it, and the honest score

I wrote a small test (`eval.py`) with questions I already know the answers to. It checks whether the app's answer contains the right fact, and prints the actual answer whenever it gets one wrong, so I can see why.

Right now it scores **4 out of 5**. The one it misses ("how is the President elected?") is a search problem: the words "president" and "election" appear on so many pages that the single page which actually answers gets buried.

**Something I tried that didn't work:** I added a tool called **FlashRank** that re-sorts the parts to put the most relevant first. I tested the app with it and without it, and it actually made the score *worse* (4 down to 2) on this dense legal text, so I removed it. I kept the numbers to back up the decision.

## What I'd improve next

- Fix the one hard question with a smarter search, or a re-ranker built for legal text.
- Make the test judge answers by meaning, not exact words. It once marked a correct answer wrong because it said "eleven" instead of "11".
- Let people upload their own document instead of only the Constitution.

## Run it yourself

Needs Python 3.11+ and an Anthropic API key.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env      (then paste your ANTHROPIC_API_KEY into .env)

python store.py             (reads the Constitution and builds the searchable store)
uvicorn main:app --port 9000
```

Then open http://127.0.0.1:9000

## The tools, in one line each

- **FastAPI** — turns my Python code into a web app with a question endpoint.
- **FastEmbed** — turns text into the numbers used for the meaning search.
- **Chroma** — stores those numbers and finds the closest ones to a question.
- **BM25** — searches by matching actual words.
- **Claude** — the AI that writes the final answer from the parts it is given.
