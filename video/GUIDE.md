# Working with video

Watch it, choose the tool, cut, then watch and listen to the result. Footage stays on this machine: do not send unreleased clips to an online service without asking.

## 1. Watch before you talk about it
`.venv/bin/python video/watch.py <clip>`

It writes stamped frame sheets and `watch.json` (cut times, loudness, silences, timed speech) to `out/watch/<name>/`. Open every sheet and read the transcript. For a detail, look closer: `--from 12 --to 18 --every 0.25`.

- **A link instead of a file.** Ask for the file. If the `watch-video` skill is installed it can fetch a post the person is allowed to download.
- **Several clips.** Run it on each, then list what every clip has: who, what happens, the best seconds, sound quality.
- **Studying a reference reel.** Report the hook (first two seconds), the length of each beat, cuts per second, where text appears and for how long, how sound marks the cuts, and the last frame. Give times. Say what you measured and what you judged by eye.
- **Spoken words.** A transcript marked rough is for finding moments. Before any word goes on screen, rerun with `--model large-v3` or have a person listen. Hinglish is often misheard, names most of all.
- `watch.py` finds sudden cuts only. It misses dissolves and can count a flash as a cut.

## 2. Pick the tool

| Job | Use |
|---|---|
| Any ScoopWhoop or Faceoff format | this skill: copy the recipe in `render/edits/`, run `render/edit.py`. Always first choice; it holds the brand's timing, type and kits |
| Beat-synced or genre edit, talk clip into hype cut, remake of a reference edit | `edit-director` from the edit-studio plugin, if installed. It is not part of this repository |
| Captions on a talking clip | HyperFrames `embedded-captions` |
| Designed cards or lower thirds over a talking clip | HyperFrames `talking-head-recut` |
| Motion graphics, explainer or a promo with no footage | HyperFrames `hyperframes` (it picks the workflow) |
| An animated film in a named visual style | `lemo-opuscar`, if installed |
| Choosing or checking sound | `earshot` |
| Building a full soundtrack | `real-sound`; kit sounds first, then `tools/openverse.py` |

If the tool is missing, run `./setup.sh` to see what is installed, tell the person what would be downloaded and its size, and install only after a yes. If they say no, do the job with `render/edit.py` and say what it cannot do.

When another tool makes the picture, the brand rules still hold: fonts and colours from the format's `spec.yaml`, copy through `agents/writer.md`, no invented facts.

## 3. Cut for the joke
Read `agents/humour.md` for whether to joke at all. In the edit:
- Let the set-up finish, then cut. Leave the reaction a beat longer than feels right. Silence is a punchline too.
- One gag at a time: a zoom, a sound and a caption on the same frame cancel each other out.
- The caption never gives the line away before it is said.
- Never cut someone's words so they appear to say something they did not.

## 4. Check the cut
1. `.venv/bin/python qa/reel_check.py <name>` for brand formats.
2. `video/watch.py` on the finished file, then look at every sheet: black gaps, text over faces, cut-off words.
3. `earshot` `timeline` and `critique`: sound landing on the cuts, clipping, loudness. If earshot is missing, say the sound was measured but not listened to.
4. Show the person the cut and list what is still in doubt.
