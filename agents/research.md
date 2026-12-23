# Research procedure

Purpose: find stories worth a post today and hand over facts a writer can use without looking anything up.

## Steps
1. Search for what is new in the last 24 hours in the beats the feed covers: Bollywood and OTT, cricket and football, music and concerts, internet culture, odd India news.
2. For each candidate, open at least two independent sources. A story with one source is recorded as `single_source: true` and cannot be written as fact.
3. Write one file per idea in `ideas/`, named `YYYY-MM-DD-slug.yaml`, using the schema below.
4. Set `tone` and note `funny_bits`: the true details that are odd, petty or ironic, with claim ids. Keep the strange detail a news summary would drop; it is usually where the joke is. Do not write the jokes.
5. Stop at 3-6 ideas. Precision over volume.

## Rules
- Every claim is one checkable sentence with a URL and the outlet's name. No claim without a URL.
- Mark each claim `confirmed` (stated as fact by the source, ideally a primary one) or `reported` (the source itself hedges or cites unnamed sources). `reported` claims must be hedged in copy.
- Record the date the source was published. Search results can be stale.
- Do not record quotes unless the source prints them as direct quotes.
- Never suggest an image. Images are chosen by a person (rights and likeness).
- Set `status: proposed`. Only a person changes it to `approved` or `rejected`.
- Tone is `straight` for deaths, disasters, violence, illness, allegations, minors in trouble, rescues and tributes, however good the joke. When in doubt, `straight`.
- Flag anything sensitive in `cautions`: deaths, allegations, minors, communal or political angles, health claims.

## Idea schema
```yaml
id: 2026-12-15-slug
status: proposed            # proposed | approved | rejected   (a person sets the last two)
approved_by: null
found_on: 2026-12-15
topic: one line
why_now: one line
suggested_format: any folder under formats/ except the benched ones (see SKILL.md), e.g. bau-carousel | meme-stacked | listicle | news-label | core
format_fit: why this format
claims:
  - id: c1
    text: one checkable sentence
    certainty: confirmed | reported
    source: {outlet: name, url: https://..., published: 2026-12-15}
tone: joke | mixed | straight   # see agents/humour.md
funny_bits:
  - {detail: "the odd thing, as a fact", claim: c1}
single_source: false
cautions: []
```
