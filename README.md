# media-article-coder

A small Python tool that reads a CSV of news articles and codes each one by:

- **Geography**: which region the article is about (Ontario, Quebec, national, international, and so on)
- **Media ownership**: whether the outlet is a public broadcaster, privately owned, or independent
- **Government involvement**: None, Mentioned, or Central, based on how often government terms show up

I built it after working as a research assistant at Western, where I coded articles by hand using these same kinds of categories. Doing it by hand is slow and it's easy to be inconsistent, so this is my attempt at a first pass that a person can then check.

## How to run it

No installs needed, just Python 3.

```
python coder.py sample_articles.csv -o coded.csv
```

It prints a quick summary and saves a coded CSV:

```
Articles coded: 5
geography: Ontario: 1, Atlantic Canada: 1, Western Canada: 1, Canada (national): 1, Unclear: 1
ownership: Private corporate: 2, Public broadcaster: 1, Independent: 1, Unknown: 1
government_involvement: None: 3, Central: 2
```

Your input CSV needs four columns: `id`, `outlet`, `title`, `text`.

## Changing the categories

Everything the tool looks for lives in `codebook.json`. Add place names, outlets or government keywords there and rerun. `central_threshold` sets how many government keyword hits it takes to count as "Central".

## Tests

```
python -m unittest test_coder
```

## Limits

It's keyword matching, so it can miss context (an article can say "minister" about a church minister). Treat the output as a first draft for a human coder, not a final answer. The sample articles are made up for testing.
