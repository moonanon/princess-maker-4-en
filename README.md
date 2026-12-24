# Princess Maker 4 Portable, English Patch

An English translation of *Princess Maker 4 Portable* (プリンセスメーカー4 ポータブル), the 2006 PSP version of the fourth
game in the Princess Maker series.

This repository holds the translation's source: the English script, the patch code, the lettering for the redrawn
pictures and the tools that build an English disc from **your own copy** of the game. It does not contain the game. BPS patches are available in
[releases](https://github.com/moonanon/princess-maker-4-en/releases). You can also build it yourself from the source (needed for movie subtitles).

The script is translated from the Japanese and localized rather than rendered word for word, in the same house style as
my [*Faery Tales Come True*](https://github.com/moonanon/princess-maker-3-en) and
[*Legend of Another World*](https://github.com/moonanon/princess-maker-another-world-en) patches: natural dialogue, a voice
for each character and short menu words, keeping the meaning, the jokes and the tone. Your daughter calls you Daddy when
she is small and Father once she is older.

A few lines about the girls, mostly in the vacation and swimsuit scenes, are milder than in the Japanese.

**The whole game is fully playable in English.** Issue reports are welcome, whether it's a bug or a line that reads
awkwardly. I tend to keep refining things, so there may be further releases, but the patch is perfectly playable as it
is.

# About the Game

*Princess Maker 4* leans further into story than the games before it. Your daughter's friends grow up beside her and have
troubles of their own, the townspeople gossip about current events, and the demon race may not simply be the "evil" race. 
There is a lot more talking, which may or may not be up your alley. It's also a controversial title as the original PM4 
was steadily being developed and showcased. Needless to say that when this game came out with its different artstyle, setting,
and showcasing a totally unfamiliar daughter, it was a massive rugpull. Still, it's a decent entry.

## Screenshots

| | |
| --- | --- |
| ![Title screen](docs/screenshots/title.png) | ![Room menu](docs/screenshots/room.png) |
| ![Watching the tournament](docs/screenshots/tournament.png) | ![Out with Lee](docs/screenshots/lee.png) |
| ![Meeting Valois in the Netherworld](docs/screenshots/valois.png) | ![The dragon of the Netherworld](docs/screenshots/dragon.png) |
| ![Kreis and his maid tavern](docs/screenshots/kreis.png) | ![The peddler's goods](docs/screenshots/peddler.png) |

### A few lines

> **Cube, your butler:** At this rate I shall soon be out of a job.

> **Christina:** Hohoho, do not be shy. In the right clothes, even you could look like a lady. Perhaps.

> **The castle gatekeeper:** If war breaks out, I'll be the first one there! ...If they call me.

> **Valois:** Hmph. I've never once thought human food tasted good. ...Hey, old man, one more.

> **The fortune teller:** What's that? I was withered to begin with? You may be right. Hya hya hya hya!

> **Baenabacota, the tavern keeper:** Not that you'll ever get drunk on milk, no matter how much you drink! Bwahahahaha!

> **Your daughter:** Father... Thank you for everything... I love you so much, Father.

## How to play (Spoilers!)

**Cross confirms and Circle cancels**, the other way round from the Japanese game.

**The loop.** Each month you fill in her **Schedule** with lessons, jobs, rest or a vacation. Lessons cost money and raise
her stats; jobs earn money, and pay better the longer she sticks with them. More lessons and jobs open up as she meets
people around town, so send her out.

**Watch her health.** If she works without a break, she falls ill. The **Health** menu sets how she eats: Balanced
is a safe choice, Hearty costs more but makes her sturdy, and Diet wears her down. Clothes can stop fitting.

**Talk to her**, and be fair. Neglect her and she turns delinquent.

**The Harvest Festival** comes once a year, with a tournament, an Art Festival and a Dance Contest. She needs a dress
that fits to dance, and a finished work to show at the Art Festival.

**Her heritage** is stirred by visits to the Netherworld and held back by holy water from the church. Which of those
you want is up to you.

**Endings.** There are 37. [ENDINGS.md](ENDINGS.md) lists them all and how to reach them. **It is full of spoilers.**

## Applying the patch

You'll need your own dump of the game (ULJM-05169, an `.iso` of 806,748,160 bytes, md5 `7ecd0f2039eccea7e3ec4c0f23d15f86`) and a BPS patcher like [Flips](https://github.com/Alcaro/Flips). Grab the
`.bps` file from the [latest release](https://github.com/moonanon/princess-maker-4-en/releases/latest), open it in Flips, pick your
dump, and it'll save a patched copy that's ready to play. If Flips says the patch isn't intended for your file, you've got a
different version of the game or a bad dump.

**The patch doesn't include the translated movies**, so the opening, the character introduction and the ending credits will
be in Japanese. The English versions are re-encoded from the game's own video, and I'd rather not distribute that. If you
want them, you'll have to build the disc yourself by following the steps under [Building](#building), which include making
the three movies.

## Requirements

- Python 3.10 or later and the packages in [`requirements.txt`](requirements.txt): `pip install -r requirements.txt`
- Fonts, all free and open-licensed (copies with their licences are in `src/font/`): [Nunito](https://fonts.google.com/specimen/Nunito), [Crimson Pro](https://fonts.google.com/specimen/Crimson+Pro)

## Building

You only need this for the movie subtitles. Otherwise the [patch](#applying-the-patch) is easier.

You need:

- the Japanese disc image as `roms/base.iso` (ULJM-05169, 806,748,160 bytes, md5 `7ecd0f2039eccea7e3ec4c0f23d15f86`)
- Python 3.10 or later with [Pillow](https://pypi.org/project/pillow/)
- LLVM (`llvm-mc` and `llvm-objcopy` on the PATH)
- for the subtitled videos: `ffmpeg` with libx264, and the Python packages `numpy` and `opencv-python`

Then, from the repository folder:

```sh
python3 tools/rom/cvm.py extract      # the game's files, into build/data
python3 tools/gfx/entry.py            # name-entry pictures
python3 tools/gfx/redraw.py           # all other pictures
python3 tools/movie/make.py op        # opening   (optional; each video takes a while)
python3 tools/movie/make.py ad        # character introduction
python3 tools/movie/make.py ed        # ending credits
python3 tools/build.py                # build/princess-maker-4-en.iso
```

Videos you skip stay in Japanese. Play the result in PPSSPP or on a PSP that runs disc images.

## AI disclosure

AI was used to make this translation. It translated the script from the Japanese, with direction and corrections by a human
editor. It also helped with the reverse engineering: the patch code, the redrawn lettering, the build tools, and additional
tooling.

## Known issues

- The song in the character video (it plays when the title screen is left alone) has English subtitles, and its job cards
  are in English.
- The subtitled videos have been re-encoded to suit a real PSP's video decoder, but that has not been tested on a
  console yet.

## What is where

| Path | What |
| --- | --- |
| `src/text/script-en.json` | The English script, keyed by each line's place in the game's script file. |
| `src/font/` | The fonts used for the redrawn pictures and subtitles. |
| `tools/` | Disc, script, executable, picture and video tools (see [`tools/README.md`](tools/README.md)). |

## Credits

*Princess Maker 4* © GAINAX/GeneX. This is an unofficial fan translation, not affiliated with or endorsed by the rights
holders. Never distribute the disc image, original or patched.

Fonts in `src/font`: Nunito and Crimson Pro, under the SIL Open Font License (texts alongside).
