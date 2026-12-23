# ScoopWhoop Content OS

ScoopWhoop Content OS is a Claude skill for creating ScoopWhoop and SW Faceoff Instagram content in the formats the brands already use. Give it an idea, a link or footage. It researches the subject, writes the copy, renders slides or cuts a reel, checks the result against the format, and shows you a draft with any open doubts. It never posts. A person approves the idea, the draft and the final piece.

## What it can make

| Kind | Formats |
|---|---|
| Carousels | BAU carousel, Showbiz round-up, byline piece, meme carousel, Paneer of the Week, listicle, Faceoff stat cards |
| Main-feed reels | News-label reel, "___ Core" compilation, Drunk Opinion, Casual Jams, Public Announcements |
| Faceoff game shows | Guess Who, Guess the ___, Bidding War, Leave the Room |

Each format has a `spec.yaml` under `formats/`. Every value in a spec is tagged with its source: measured from a live post, read from a brand kit, or assumed. Assumed values are guesses, and the skill labels them as such.

## Install

You need a Mac with Claude Code, Python 3, Node, ffmpeg and the Brave browser.

```bash
git clone https://github.com/SirMobyi/scoopwhoop-content-os.git ~/.claude/skills/scoopwhoop-content-os
```

```bash
cd ~/.claude/skills/scoopwhoop-content-os && ./setup.sh base
```

This installs what you need to make posts and cut reels. The skill also supports tools for video, sound and copy review. Run `./setup.sh` with no arguments to see which tools you have installed. Add the ones you want by name:

```bash
./setup.sh sound copy motion
```

| Name | Adds | Size |
|---|---|---|
| `base` | The Python packages this skill needs | About 400 MB |
| `sound` | earshot and real-sound, for checking and building soundtracks | About 2.2 GB with its models |
| `copy` | slopmonster, for reviewing copy. Its second pass needs the Codex CLI | Small |
| `motion` | HyperFrames, for captions, motion graphics and explainers | A Claude Code plugin |
| `films` | lemo-opuscar, for animated films in set styles (optional) | A Claude Code plugin |

Each tool is downloaded from its maker. Tools you already have are left alone. `THIRD_PARTY.md` lists the makers and licences.

The repository includes ScoopWhoop's brand fonts, Cook Conthic and JUST Sans, in `assets/fonts`. They are for the team's use.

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
- "Watch this reel and tell me how it is cut." The skill pulls frames, cut times, loudness and a transcript from the file, then breaks down the edit with times.
- "Make the memes funnier." Three writers draft separately, an editor keeps the best lines, and a fresh reader cuts what does not land.
- "Find a crowd cheer sound." The skill searches Openverse for openly licensed audio and fetches only the sound you choose.

If the skill cannot confirm a name, price or score from the supplied material, it asks you. If the fact remains unknown, it leaves it off the screen and lists it as a doubt.

## Update

GitHub does not send new versions to your machine. When you open the dashboard, the skill checks for an update and tells you. To install it, say "update the skill" in Claude, or run:

```bash
cd ~/.claude/skills/scoopwhoop-content-os && ./update.sh
```

Then ask Claude to update the dashboard. The page on claude.ai does not update by itself. Your ideas, drafts, renders, footage and logos stay as they are. If you edited one of the skill's own files, the update stops and shows you which file changed.

If you installed the skill before 23 December 2026, your copy does not have `update.sh` yet. Paste this into Claude once:

> Update my scoopwhoop-content-os skill from https://github.com/SirMobyi/scoopwhoop-content-os. If SKILL.md was edited to hold my dashboard's slug, save the slug as {"slug": "..."} in tracker/dashboard.local.json and restore SKILL.md first. Then pull, run tracker/build.py, and update my dashboard with the page and every file in tracker/previews.

This works for copies installed with `git clone`. If you downloaded a zip, install again with the command above, then copy your `ideas/`, `items/`, `out/` and `assets/` folders across.

## Video

`video/watch.py` lets Claude inspect a clip. It saves frames stamped with their times and lists the cuts, loudness and speech. It runs on your Mac and uploads nothing.

For the edit itself, `video/GUIDE.md` tells Claude which tool to use. ScoopWhoop and Faceoff formats are always cut with this skill's own recipes. Captions and motion graphics go to HyperFrames, and sound checks go to earshot.

The guide also uses the edit-studio plugin for beat-synced edits if you have it. That plugin is not included here because its code comes without a licence that allows sharing.

## Humour

The writing agents read `agents/humour.md`, which is based on jokes from ScoopWhoop's own feed. It covers which stories to joke about, how to find the odd detail in the facts, and what to cut. Deaths, disasters, allegations and similar stories are always played straight. On those stories, the copy check rejects any joke the writer has logged and any laughing emoji. A person still has to read for tone.

A person also decides whether something is funny enough to post.

## The dashboard

The dashboard is a page on claude.ai that the skill builds from this folder. It has five views.

![The dashboard's Start a piece view: format cards with their template previews](docs/dashboard-start.png)

The previews use openly licensed photos and drawn players as placeholders, and the reel previews have no sound. Photo credits are in `tracker/previews/SOURCES.tsv`.

| View | What you do there |
|---|---|
| Start a piece | Pick a format from preview cards, fill in direction, copy the brief into Claude |
| Ideas | Generate quick ideas from a web search, and approve, reject or delete researched ones |
| In progress | See each draft with its previews and open doubts |
| Tracker | Keep one row per piece, from idea to posted |
| Formats | See where each format stands and what its template looks like |

Claude renders and cuts content on the machine where the skill is installed. The dashboard page cannot do that work. Decisions made on the page are saved, and the skill picks them up the next time it runs.

The first time the skill runs on a new account, it creates that account's own dashboard. It keeps the address in `tracker/dashboard.local.json` on your machine. The format previews come with the repository, so the cards have pictures from the start.

## What is in this folder

| Path | Contents |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `setup.sh` | Shows what is installed and adds the parts you name |
| `update.sh` | Brings in the latest version from GitHub |
| `agents/` | How to research ideas, write copy and make it funny |
| `formats/` | One folder per format: the spec and the HTML templates |
| `voice/` | Notes on how ScoopWhoop's published captions and slides read |
| `render/` | Scripts that turn copy into slides and footage into reels |
| `video/` | The video watcher and the guide to picking an editing tool |
| `qa/` | Layout, copy, logo and face checks, and the scoring rubric |
| `tools/openverse.py` | Search and fetch for openly licensed sound |
| `tracker/` | The dashboard's page, styles, format previews and build script |

## Rules the skill keeps

- It keeps each format as it is. It does not redesign.
- Every fact in a piece traces to a source in the idea file. It does not invent numbers, quotes or dates.
- A person supplies or clears every photo, clip and sound before a post goes out. Placeholder files are for layout tests only.
- If it cannot open a source, file or post, it says so.

## Limits

- Fonts are confirmed for some formats and are closest matches for others. `fonts.yaml` has the list.
- The colour grade for log footage was made for this skill. It is not the design team's grade.
- Transcripts from the quick speech model are rough, especially in Hinglish. Check any spoken line by ear before it goes on screen.
- The face check and cut-outs need macOS.
- Openverse allows only a few searches a day without a free key. Set `OPENVERSE_TOKEN` if you have one.
