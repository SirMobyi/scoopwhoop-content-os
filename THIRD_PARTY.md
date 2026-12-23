# Tools this skill works with

`setup.sh` installs these from their makers' own repositories. Their code is not copied into this one, and each keeps its own licence.

| Tool | What it does here | Maker | Licence | Version tested |
|---|---|---|---|---|
| [earshot and real-sound](https://github.com/Leonxlnx/earshot) | listens to, checks and builds sound | Leon Lin | MIT | 591fa3e |
| [slopmonster](https://github.com/ItsssssJack/SlopMonster) | reviews copy | Jack Roberts | MIT | 3fc9787 |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | captions, motion graphics, explainers | HeyGen | Apache 2.0 | 0.8.171 |
| [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) | animated film styles, optional | LemoLab | MIT | b5e8ef9 |

HyperFrames and lemo-opuscar install through Claude Code's plugin system, which fetches their current version.

earshot downloads two open models, which carry their own licences. The speech step uses OpenAI's Whisper models through whisper.cpp or faster-whisper.

**Used if present, not included.** The edit-studio plugin (`edit-director`) states no licence for its own code, so it is neither copied nor installed by this repository. Install it yourself if you have a copy you may use.
