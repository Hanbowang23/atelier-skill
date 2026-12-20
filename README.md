# Atelier

**Personal art direction for AI assistants.** Start from a brief, explore a visual idea and check the finished work. Bring in past preferences only when they help.

![Moonlight above layers of blue mountains, with wind sweeping through a field of silver grass.](docs/gallery/nocturne.jpg)

**Nocturne in Grass** · Drag across the field to change the wind. The grass bends. Turn on sound to hear the wind pluck the strings.

[Use Atelier](#use-atelier-with-an-assistant) · [Explore your taste](#explore-your-taste-with-offline-studio) · [Read the skill](atelier/SKILL.md) · [MIT license](LICENSE)

## Selected work

<p>
  <img src="docs/gallery/home-closed.jpg" width="49%" alt="A closed book with the Chinese character for home spanning its two covers.">
  <img src="docs/gallery/home-open.jpg" width="49%" alt="The two halves slide apart to reveal an apartment floor plan and rooms to explore.">
</p>

**Taking Home Apart** · The Chinese character 家 means *home*. Slide its two halves apart to find a floor plan. Each room holds a memory.

<p>
  <img src="docs/gallery/air-mail.jpg" width="32%" alt="A swallow crosses the perforations between two stamps in different seasons.">
  <img src="docs/gallery/side-b.jpg" width="32%" alt="Ripples of rain on a black record against a vermilion sleeve.">
  <img src="docs/gallery/school.jpg" width="32%" alt="Small fish gather into the silhouette of a whale.">
</p>

**Air Mail** · Carry a letter between seasons. **Side B** · Move the needle to change the pitch of rain. **School** · Scatter a whale into a school of fish.

*These stills come from earlier interactive projects made with Atelier and an AI assistant. The original artwork retains its Chinese lettering. Open an image to see it in detail.*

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

## Explore your taste with Offline Studio

Offline Studio is an optional visual preference notebook. It helps you compare designs and save the reasons behind your choices. You can start creating with Atelier without completing a survey.

![Two Tidal Live posters from the offline studio. The same waves run horizontally on the left and diagonally on the right.](studio-preview.svg)

*Which poster would you keep? “The diagonal waves make the show feel louder” gives an assistant more to work with than “I like the one on the right.”*

[Download Studio](https://github.com/Hanbowang23/atelier-skill/raw/refs/heads/main/atelier/assets/studio.html) and open the HTML file in a browser. It runs offline without an account, a model or a Python installation. You can also [inspect the source](atelier/assets/studio.html).

1. Pick a session of 4, 8 or 12 pairs. Choose either design, like both, reject both, express no preference or skip.
2. Add a reason if something catches your eye. Use **+ Add** to save your own reference or a pair of images. Open **My profile** to review, edit or remove entries.
3. Export a backup. To use the profile in a conversation, share only the entries you want the assistant to see.

The pairs explore a few design choices. A single vote is weak evidence for a lasting preference.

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
