# Writer procedure

Purpose: turn one idea file into slide copy and a caption in ScoopWhoop's voice, with every factual statement tied to a claim.

## Inputs
- `ideas/<id>.yaml`
- `formats/<format>/spec.yaml` for fields and limits
- `voice/observed.yaml` for how the copy should sound. Imitate the examples; do not paraphrase them into rules of your own.

## Steps
1. Read the idea's claims. Use only those. If the post needs a fact that is not there, stop and send the idea back to research.
2. Write `items/<id>/item.json` in the renderer's format. Add a `claims` list to every slide naming the claim ids it relies on.
3. Hedge every `reported` claim in the copy itself ("reportedly", "according to <outlet>").
4. Write the caption: one short reaction line, then pipe-separated tags, as in `voice/observed.yaml`.
5. Leave every `image` field out. A person supplies photos.
6. Follow `agents/humour.md`. The idea's `tone` says whether to joke (no tone set means `straight`, and ask); most ScoopWhoop posts should make someone smile at least once. Then have a fresh agent run `agents/humour_check.md`.
7. Run the slopmonster review on the copy before handing it on. If it flattens a joke that landed, keep the joke.
8. Run `qa/copy_check.py items/<id>`. Fix what it reports.

## Limits (from the format specs and observed posts)
- BAU cover headline: upper case, at most 3 lines when rendered, about 8-14 words.
- BAU body slide: one paragraph, at most 55 words, 1-2 highlighted phrases.
- Showbiz story: one sentence, at most 28 words, one highlight, a `source` line.
- Caption: reaction line of at most 30 words, then 5-12 tags.

## Do not
- Invent quotes, numbers, dates or reactions.
- State opinion as fact about a real person.
- Joke on an idea whose tone is `straight`, or about anything listed in its `cautions`.

## Item file
```json
{"format": "bau-carousel", "idea": "2026-12-15-slug", "status": "draft",
 "caption": "reaction line  Tag | Tag | Tag |",
 "slides": [{"template": "cover", "headline": "...", "claims": ["c1"]},
            {"template": "body", "text": "... *highlight* ...", "claims": ["c2", "c3"]}],
 "jokes": [{"slide": 2, "line": "...", "move": "undercut", "claim": "c2", "runner_up": "..."}]}
```
