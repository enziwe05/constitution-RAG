# Ask the Constitution

Ask a question about the South African Constitution. Get an answer built only from the text, with the page it came from. If the Constitution doesn't say, it tells you, instead of guessing.

**Live demo:** https://constitution-rag.onrender.com (first load can take a moment; free hosting sleeps when idle)

## What it does

- Answers questions using only the Constitution.
- Shows the page each answer came from.
- Says "I don't know" when the answer isn't in the text.

## How it works

I ask a question. The app:

1. Finds the parts closest in meaning. **FastEmbed** turns text into numbers. **Chroma** stores and searches them.
2. Also matches the actual words, using **BM25**. I added stemming so "elected" and "elect" count as one word.
3. Hands the best parts to **Claude**, told to answer only from them.
4. Sends the answer and page numbers back through **FastAPI**.

## Why I built it this way

- **FastEmbed, not sentence-transformers.** The old tool pulled in torch, about 2 GB. Too big for a free server. FastEmbed gives the same results at a fraction of the size. I checked the answers stayed identical before trusting it.
- **Two searches, not one.** Meaning-search alone missed questions with unusual words. Word-search caught them. Each covers the other's blind spot.
- **It won't guess.** Claude only answers from the parts it's given. No evidence, no answer.
- **The Constitution as the sample.** Public. Easy to check. No private data.
- **A spend-capped key.** The public demo runs on a separate Anthropic workspace with a monthly limit, so it can't drain my credits.

## How I tested it

- A small test set in `eval.py`, questions I know the answers to.
- It prints the wrong answers, so I can see why they failed.
- Score: **4/5**. The miss ("how is the President elected?") is a search problem, "president" and "election" sit on too many pages, so the one that answers gets buried.

## What I tried that failed

- I added a re-ranker (**FlashRank**) to re-sort the parts.
- I tested the app with it and without it.
- It made the score worse (4 to 2) on dense legal text. So I removed it.
- I kept the numbers to back the decision.

## What I'd do next

- Fix the hard question with a smarter search, or a re-ranker built for legal text.
- Make the test judge by meaning, not exact words. It once failed a correct answer for saying "eleven" instead of "11".
- Let people upload their own document.

## Run it

Needs Python 3.11+ and an Anthropic key.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      (then paste your key into .env)
python store.py             (builds the search store from the Constitution)
uvicorn main:app --port 9000
```

Open http://127.0.0.1:9000

## Tools

- **FastAPI** — serves my Python code as a web app.
- **FastEmbed** — turns text into the meaning-numbers.
- **Chroma** — stores those numbers and finds the closest ones.
- **BM25** — matches the actual words.
- **Claude** — writes the final answer from the parts it's given.
