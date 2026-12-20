# Atelier

**Personal art direction for AI assistants.** Start with the brief. Bring in past choices only when they help. Check the finished work before handing it over.

[Read the skill](atelier/SKILL.md) · [Try the offline studio](#try-the-offline-studio) · [Run the checks](#run-the-checks) · [MIT license](LICENSE)

![Two Tidal Live posters from the offline studio. The same waves run horizontally on the left and diagonally on the right.](studio-preview.svg)

*Which poster would you keep? “The diagonal waves make the show feel louder” gives an assistant more to work with than “I like the one on the right.”*

## Try the offline studio

[Download Studio](https://github.com/Hanbowang23/atelier-skill/raw/refs/heads/main/atelier/assets/studio.html) and open the HTML file in a browser. It runs offline without an account, a model or a Python installation. You can also [inspect the source](atelier/assets/studio.html).

1. Pick a session of 4, 8 or 12 pairs. Choose either design, like both, reject both, express no preference or skip.
2. Add a reason if something catches your eye. Open **My profile** to review, edit or remove entries.
3. Export a backup. To use the profile in a conversation, share only the entries you want the assistant to see.

The pairs explore a few design choices. A single vote is weak evidence for a lasting preference.

## Use Atelier with an assistant

Clone the repository or download its source.

```sh
git clone https://github.com/Hanbowang23/atelier-skill.git
cd atelier-skill
```

Install the entire [atelier](atelier/) directory in a host that supports `SKILL.md`. Keep the subdirectories together, with `SKILL.md` directly inside `atelier/`. Follow your host’s instructions for loading skills. If it supports explicit invocation, try this brief.

> Use $atelier to design a mobile poster for a midnight jazz show. Make the start time easy to spot. Take creative risks, then check the poster at phone size.

For a personal comparison, attach two designs and a few examples of feedback.

> Which version would I probably keep? Use only the feedback I attached. Separate my preferences from readability issues and tell me where the evidence is thin.

The assistant creates the work. Image generation, browsing and code execution depend on the host. Remove the skill folder to uninstall it.

## Explore the guides

| Guide | What you can do |
| --- | --- |
| [Taste discovery](atelier/references/discovery.md) | Explore visual choices in short sessions. |
| [Personal references](atelier/references/memory.md) | Find relevant feedback and trace it back to its source. |
| [Design comparisons](atelier/references/selection.md) | Prepare blind ballots and separate taste from technical faults. |
| [Quality checks](atelier/references/quality.md) | Inspect typography, layout and charts before delivery. |

### Optional command-line tools

Use Python 3.10 or later. Run these examples from inside `atelier/`. Adjust paths to keep personal files outside the repository.

```sh
python3 scripts/taste.py find ../../profile.json poster --evidence
python3 scripts/taste.py build ../../profile.json ../../studio-personal.html
```

For a static ballot, install Pillow and prepare equally sized images using the [example manifest](atelier/references/selection.md).

```sh
python3 scripts/ballot.py prepare ../../manifest.json ../../ballot
```

## Privacy and limits

- Studio stores data in the browser and does not sync it to your assistant. Export before moving, upgrading or deleting it. Browser settings and file paths can affect storage.
- Keep profile exports, personalized HTML, original images, answer keys and lock files private. Personalized pages contain readable data. Give each source a unique ID to avoid excluding unrelated records together.
- Automated checks sample the page and can miss small overlaps. Inspect the rendered work at the sizes you plan to deliver.

## Run the checks

In a fresh virtual environment, run the following from the repository root. Choose an output directory that does not exist yet.

```sh
python3 -m pip install Pillow PyYAML playwright
python3 -m playwright install chromium
python3 -B atelier_accept.py atelier results
```

The [acceptance suite](atelier_accept.py) uses synthetic profiles and generated shapes. It checks software behavior. It cannot establish whether a design looks better. To try Firefox or WebKit, install the corresponding Playwright engine, set `BROWSER=firefox` or `BROWSER=webkit` and use a fresh results directory. Some font and overlap checks require Chromium.

## Contributing

[Open an issue](https://github.com/Hanbowang23/atelier-skill/issues) with the version, steps to reproduce, expected behavior and actual result. Use synthetic examples and remove private material before sharing.

## License

Copyright (c) 2026 Hanbowang23. Released under the [MIT License](LICENSE). Your own references, private archives and third-party assets are separate.
