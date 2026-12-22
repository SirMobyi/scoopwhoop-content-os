# ScoopWhoop Content OS

ScoopWhoop Content OS is a Claude skill for creating ScoopWhoop and SW Faceoff Instagram content in the formats the brands already use. Give it an idea, a link or footage. It researches the subject, writes the copy, renders slides or cuts a reel, checks the result against the format, and shows you a draft with any open doubts. It never posts. A person approves the idea, the draft and the final piece.

## What it can make

| Kind | Formats |
|---|---|
| Carousels | BAU carousel, Showbiz round-up, byline piece, meme carousel, Paneer of the Week, listicle, Faceoff stat cards |
| Main-feed reels | News-label reel, "___ Core" compilation, Drunk Opinion, Casual Jams, Public Announcements |
| Faceoff game shows | Guess Who, Guess the ___, Bidding War, Leave the Room |

Each format has a `spec.yaml` under `formats/`. Every value in a spec is tagged with its source: measured from a live post, read from a brand kit, or assumed. Assumed values are guesses, and the skill identifies them as such.

## Install

You need a Mac with Claude Code, Python 3, Node, ffmpeg and the Brave browser.

```bash
git clone https://github.com/SirMobyi/scoopwhoop-content-os.git ~/.claude/skills/scoopwhoop-content-os
```

```bash
cd ~/.claude/skills/scoopwhoop-content-os && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

The repository includes ScoopWhoop's brand fonts, Cook Conthic and JUST Sans, in `assets/fonts`. They are for the team's own use.

Add the other brand files (logos, show kits and placeholder photos) to the locations listed in `assets/README.md`. These files belong to the team and are not included in the repository. Without them, posts render without logos, and Faceoff reels have no graphics or sounds.

## Use

Open Claude Code and type:

```
/scoopwhoop-content-os
```

On its own, the command opens the dashboard. Add a request after it to start the skill on that request. For example:

- "Find five ideas about cricket this week." The skill researches and lists each idea with its sources and a suggested format, then waits for your approval.
- "Make a BAU carousel from this link." The skill writes the slides and caption, renders them and shows you the draft.
- "Here is the footage folder from Tuesday's shoot." The skill reviews the files, then asks which format you want and for any missing direction, such as length, moments to keep, names or on-screen wording.
- "Find a crowd cheer sound." The skill searches Openverse for openly licensed audio and fetches only the sound you choose.

If the skill cannot confirm a name, price or score from the supplied material, it asks you. If the fact remains unknown, it leaves it off the screen and lists it as a doubt.

## The dashboard

The dashboard is a page on claude.ai that the skill builds from this folder. It has five views.

![The dashboard's Start a piece view: the status band, the tabs and the first row of format cards with their template previews](docs/dashboard-start.png)

The photos in the previews are openly licensed placeholders for layout tests.

| View | What you do there |
|---|---|
| Start a piece | Pick a format from preview cards, fill in direction, copy the brief into Claude |
| Ideas | Generate quick ideas from a web search, and approve, reject or delete researched ones |
| In progress | See each draft with its previews and open doubts |
| Tracker | Keep one row per piece, from idea to posted |
| Formats | See where each format stands and what its template looks like |

Claude renders and cuts content on the machine where the skill is installed. The dashboard page cannot do that work. Decisions made on the page are saved, and the skill picks them up the next time it runs.

The first time the skill runs on a new account, it creates the dashboard and writes its address into `SKILL.md`.

## What is in this folder

| Path | Contents |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `agents/` | How to research ideas and how to write copy |
| `formats/` | One folder per format: the spec and the HTML templates |
| `voice/` | Notes on how ScoopWhoop's published captions and slides read |
| `render/` | Scripts that turn copy into slides and footage into reels |
| `qa/` | Layout, copy, logo and face checks, and the scoring rubric |
| `tools/openverse.py` | Search and fetch for openly licensed sound |
| `tracker/` | The dashboard's page, styles and build script |

## Rules the skill keeps

- It keeps each format as it is. It does not redesign.
- Every fact in a piece traces to a source in the idea file. It does not invent numbers, quotes or dates.
- A person supplies or clears every photo, clip and sound before a post goes out. Placeholder files are for layout tests only.
- If it cannot open a source, file or post, it says so.

## Limits

- Fonts are confirmed for some formats and are closest matches for others. `fonts.yaml` has the list.
- The colour grade for log footage was made for this skill. It is not the design team's grade.
- The face check and cut-outs need macOS.
- Openverse allows only a few searches a day without a free key. Set `OPENVERSE_TOKEN` if you have one.
