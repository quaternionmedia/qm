# Systems map

The [media tools](index.md) stand on a second set of tools: the ones used to write, check and ship them. This page shows how the two connect, and says which of them are open source.

Every view of the systems draws one map, which `uv run qm systems` prints: this page, and the Map and Space panels of the [dashboard](../ref/ci/demos.md#the-splash-page). To add a link, add a line under `links:` in `ci/credits-registry.yaml`.

## The links between tools

<!-- links: begin, written by `uv run qm credits --write` -->

```mermaid
flowchart LR
  n0["Agent harness"] --> n1["qm"]
  n2["Ollama"] --> n3["qmcp"]
  n3 --> n4["alfred"]
  n5["hearth"] --> n6["ShowRunner"]
  n5 --> n7["ShowStopper"]
  n5 --> n8["carlos"]
  n5 --> n9["joe"]
  n5 --> n10["leo"]
  n9 --> n4
  n11["otto"] --> n4
  n12["screenplay-tools"] --> n6
  n13["rad"] --> n14["codecartographer"]
  n13 --> n15["dossier"]
  n5 --> n16["apothecary"]
  n5 -.-> n17["holophonor"]
  n5 -.-> n18["midiphonor"]
  n5 -.-> n19["wolf"]
  n5 -.-> n20["ludwig"]
  n5 -.-> n21["waveofhormuz"]
  n5 -.-> n22["loopwall"]
  n5 -.-> n23["qmetronome"]
  n5 -.-> n24["stomp"]
  n5 -.-> n25["uPhonor"]
  n5 -.-> n26["Cuelist-python"]
  n5 -.-> n27["QLab-python"]
  n5 -.-> n28["TheatreMix-python"]
  n5 -.-> n29["cesar"]
  n5 -.-> n30["aes"]
  n5 -.-> n31["ira"]
```

A dotted arrow is planned.

| From | To | What passes |
|---|---|---|
| Agent harness | qm | AGENTS.md, read before any work starts |
| Ollama | qmcp | Answers from a local model, in tests and in real work |
| qmcp | alfred | Renders and captions, behind a person's approval |
| hearth | ShowRunner | The contract by which one app cues another |
| hearth | ShowStopper | The contract by which one app cues another |
| hearth | carlos | The contract by which one app cues another |
| hearth | joe | The contract by which one app cues another |
| hearth | leo | The contract by which one app cues another |
| joe | alfred | Transcribed sound, through vox |
| otto | alfred | Every frame and render |
| screenplay-tools | ShowRunner | Scripts in Fountain format |
| rad | codecartographer | The rad-interaction-contract, at a version it pins |
| rad | dossier | The rad-interaction-contract, at a version it pins |
| hearth | apothecary | The family-contract, at a version it pins |

### Planned

| From | To | What it still needs |
|---|---|---|
| hearth | holophonor | to answer hearth's contract without opening a MIDI or audio device; a fixed set of messages to replay in the demo |
| hearth | midiphonor | to name the browser it runs in; to answer hearth's contract on a given port; a real check of its own |
| hearth | wolf | to answer hearth's contract, sending MIDI nowhere; tests |
| hearth | ludwig | a stand-in for the mixing desk, so that no real one is reached |
| hearth | waveofhormuz | a branch somebody is working on; to answer hearth's contract |
| hearth | loopwall | to answer hearth's contract without opening a browser; a working link to ShowRunner |
| hearth | qmetronome | an Android emulator the demo can start |
| hearth | stomp | a stand-in for its hardware; to answer hearth's contract |
| hearth | uPhonor | a stand-in for its hardware; to answer hearth's contract |
| hearth | Cuelist-python | a plugin that ShowRunner loads |
| hearth | QLab-python | a stand-in for QLab |
| hearth | TheatreMix-python | a stand-in for TheatreMix |
| hearth | cesar | a way to run with no lighting or video device |
| hearth | aes | a sender and a receiver on one machine, with lost sound counted |
| hearth | ira | a stand-in for the lights, so that no real rig is reached |

<!-- links: end -->

OSC, MIDI, sACN and Art-Net would link the media tools to WLED, OpenDeck, Open Stage Control and Chataigne. Nobody has tested one.

## The tools, layer by layer

<!-- credits: begin, written by `uv run qm credits --write` -->

| Layer | Tool | Open source | Licence | How it is known |
|---|---|---|---|---|
| Operating system | [Windows](https://www.microsoft.com/windows) | No | proprietary | Stated in use |
| Operating system | [macOS](https://www.apple.com/macos) | No | proprietary | Stated in use |
| Operating system | [Ubuntu](https://ubuntu.com) | Yes | several | Stated in use |
| Operating system | [Linux Mint](https://linuxmint.com) | Yes | several | Stated in use |
| Editor | [VS Code](https://github.com/microsoft/vscode) | Partly: the source is MIT, and the packaged build is not | MIT | Found in a repository |
| Editor | [Android Studio](https://developer.android.com/studio) | Partly: the platform is Apache-2.0, and the packaged build is a product | Apache-2.0 | Found in a repository |
| Editor | [Obsidian](https://obsidian.md) | No | proprietary | Found in a repository |
| Agent harness | [Claude Code](https://github.com/anthropics/claude-code) | No | proprietary | Found in a repository |
| Agent harness | [Codex](https://github.com/openai/codex) | Partly: the command line is Apache-2.0, and the models it calls are a service | Apache-2.0 | Stated in use |
| Agent harness | [GitHub Copilot](https://github.com/features/copilot) | No | service | Stated in use |
| Agent harness | [Open WebUI](https://github.com/open-webui/open-webui) | Partly: source is available, with a branding clause that is not OSI-approved | Open WebUI License | Stated in use |
| Local model | [Ollama](https://github.com/ollama/ollama) | Yes | MIT | Stated in use |
| Source and CI | [Git](https://git-scm.com) | Yes | GPL-2.0 | Found in a repository |
| Source and CI | [GitHub, with Actions and Dependabot](https://github.com) | No | service | Found in a repository |
| Languages and build | [Python](https://www.python.org) | Yes | Python-2.0 | Found in a repository |
| Languages and build | [uv](https://github.com/astral-sh/uv) | Yes | Apache-2.0 or MIT | Found in a repository |
| Languages and build | [PDM](https://github.com/pdm-project/pdm) | Yes | MIT | Found in a repository |
| Languages and build | [Node.js and npm](https://nodejs.org) | Yes | MIT, Artistic-2.0 | Found in a repository |
| Languages and build | [Vite](https://github.com/vitejs/vite) | Yes | MIT | Found in a repository |
| Languages and build | [Parcel](https://github.com/parcel-bundler/parcel) | Yes | MIT | Found in a repository |
| Languages and build | [Mithril](https://github.com/MithrilJS/mithril.js) | Yes | MIT | Found in a repository |
| Languages and build | [FastAPI](https://github.com/fastapi/fastapi) | Yes | MIT | Found in a repository |
| Languages and build | [Meiosis](https://github.com/foxdonut/meiosis) | Yes | MIT | Found in a repository |
| Languages and build | [Cytoscape.js](https://github.com/cytoscape/cytoscape.js) | Yes | MIT | Found in a repository |
| Languages and build | [Kotlin and Gradle](https://github.com/gradle/gradle) | Yes | Apache-2.0 | Found in a repository |
| Languages and build | [Rust](https://github.com/rust-lang/rust) | Yes | Apache-2.0 or MIT | Found in a repository |
| Checks | [pytest](https://github.com/pytest-dev/pytest) | Yes | MIT | Found in a repository |
| Checks | [Ruff](https://github.com/astral-sh/ruff) | Yes | MIT | Found in a repository |
| Checks | [Black](https://github.com/psf/black) | Yes | MIT | Found in a repository |
| Checks | [Nox](https://github.com/wntrblm/nox) | Yes | Apache-2.0 | Found in a repository |
| Checks | [Playwright](https://github.com/microsoft/playwright) | Yes | Apache-2.0 | Found in a repository |
| Checks | [REUSE](https://github.com/fsfe/reuse-tool) | Yes | several | Found in a repository |
| Checks | [Gitleaks](https://github.com/gitleaks/gitleaks) | Yes | MIT | Found in a repository |
| Checks | [Codecov](https://about.codecov.io) | No | service | Found in a repository |
| Checks | [gdUnit4](https://github.com/MikeSchulze/gdUnit4) | Yes | MIT | Found in a repository |
| Documentation | [Zensical](https://github.com/zensical/zensical) | Yes | MIT | Found in a repository |
| Documentation | [MkDocs and Material for MkDocs](https://github.com/squidfunk/mkdocs-material) | Yes | BSD-2-Clause, MIT | Found in a repository |
| Parts, boards and games | [OpenSCAD](https://github.com/openscad/openscad) | Yes | GPL-2.0 | Found in a repository |
| Parts, boards and games | [Arduino CLI](https://github.com/arduino/arduino-cli) | Yes | GPL-3.0 | Found in a repository |
| Parts, boards and games | [ESPHome](https://github.com/esphome/esphome) | Yes | GPL-3.0, MIT | Found in a repository |
| Parts, boards and games | [Godot](https://github.com/godotengine/godot) | Yes | MIT | Found in a repository |
| Parts, boards and games | [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer) | Yes | AGPL-3.0 | Found in a repository |
| Parts, boards and games | [KiCad](https://gitlab.com/kicad/code/kicad) | Yes | GPL-3.0 | Found in a repository |
| Containers and infrastructure | [Docker](https://github.com/moby/moby) | Partly: the engine is Apache-2.0, and Docker Desktop is a product | Apache-2.0 | Found in a repository |
| Containers and infrastructure | [Kubernetes and Helm](https://github.com/kubernetes/kubernetes) | Yes | Apache-2.0 | Found in a repository |
| Containers and infrastructure | [Argo CD](https://github.com/argoproj/argo-cd) | Yes | Apache-2.0 | Found in a repository |
| Containers and infrastructure | [Traefik](https://github.com/traefik/traefik) | Yes | MIT | Found in a repository |
| Containers and infrastructure | [OpenTofu](https://github.com/opentofu/opentofu) | Yes | MPL-2.0 | Found in a repository |
| Containers and infrastructure | [ZeroTier](https://github.com/zerotier/ZeroTierOne) | Partly: some of its code is source-available | MPL-2.0 | Stated in use |
| Databases | [SQLite](https://sqlite.org) | Yes | public domain | Found in a repository |
| Databases | [MongoDB](https://github.com/mongodb/mongo) | No: the source is available, and the licence is not OSI-approved | SSPL-1.0 | Found in a repository |
| Hosting and release | [GitHub Pages](https://pages.github.com) | No | service | Found in a repository |
| Hosting and release | [PyPI](https://pypi.org) | No: a non-profit service that runs open source software | service | Found in a repository |
| Hosting and release | [Squarespace](https://www.squarespace.com) | No | service | Stated in use |
| Hosting and release | [Amazon Web Services](https://aws.amazon.com) | No | service | Stated in use |
| Hosting and release | [Google Cloud](https://cloud.google.com) | No | service | Stated in use |
| Hosting and release | [Vultr](https://www.vultr.com) | No | service | Stated in use |
| Hosting and release | [Akamai](https://www.akamai.com) | No | service | Stated in use |
| Conversation | [Discord](https://discord.com) | No | service | Stated in use |
| Conversation | [Slack](https://slack.com) | No | service | Stated in use |
| Conversation | SMS | No: an open standard, over a carrier's network | service | Stated in use |
| Music, video and design | [VCV Rack](https://github.com/VCVRack/Rack) | Partly: Rack Free is GPL-3.0, and Rack Pro is a product | GPL-3.0 | Found in a repository |
| Music, video and design | [PipeWire](https://pipewire.org) | Yes | MIT | Found in a repository |
| Music, video and design | [python-rtmidi](https://github.com/SpotlightKid/python-rtmidi) | Yes | MIT | Found in a repository |
| Music, video and design | [python-osc](https://github.com/attwad/python-osc) | Yes | Unlicense | Found in a repository |
| Music, video and design | [ImageMagick](https://github.com/ImageMagick/ImageMagick) | Partly: the source is open, under its own licence that the OSI has not approved | ImageMagick | Found in a repository |
| Music, video and design | [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Yes | LGPL-2.1, GPL-2.0 | Found in a repository |
| Music, video and design | [Adobe Creative Cloud](https://www.adobe.com/creativecloud.html) | No | proprietary | Stated in use |
| Music, video and design | [Ardour](https://github.com/Ardour/ardour) | Yes | GPL-2.0 | Common choice, not confirmed in use |
| Music, video and design | [Audacity](https://github.com/audacity/audacity) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [MuseScore Studio](https://github.com/musescore/MuseScore) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [Kdenlive](https://github.com/KDE/kdenlive) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [OBS Studio](https://github.com/obsproject/obs-studio) | Yes | GPL-2.0 | Common choice, not confirmed in use |
| Music, video and design | [Blender](https://www.blender.org) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [GIMP](https://www.gimp.org) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [Inkscape](https://inkscape.org) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [Krita](https://github.com/KDE/krita) | Yes | GPL-3.0 | Common choice, not confirmed in use |
| Music, video and design | [FreeCAD](https://github.com/FreeCAD/FreeCAD) | Yes | LGPL-2.1 | Common choice, not confirmed in use |

<!-- credits: end -->

Each row is stated by a person in `ci/credits-registry.yaml`, and this table is written from that file. A row marked "Stated in use" comes from somebody who uses the tool, and a repository may hold no trace of it. A row marked "Common choice" is an open source program that many people use for the job; nobody has said that this work relies on it.

`uv run qm credits` looks through the organisation's public repositories for tools they use or credit that are missing from the list, and prints them. A person decides what to add. [Rosters and registries](../ref/ci/registries.md#tools-and-credits) says what it reads and what it cannot see.

## What is not open source

The rows marked "No" are products and services that somebody else controls: Windows, macOS, Adobe, Obsidian, Claude Code, Copilot, GitHub, the hosting companies and the chat services. The [corpus](../ref/glossary.md#corpus){ .glossary-term } limits what depends on an agent product: its rules name none, so any [harness](../ref/glossary.md#harness){ .glossary-term } that reads `AGENTS.md` can work here. MongoDB's source is available, but its licence is not approved as open source, and it is the one database here that a media tool needs in order to run.

## What this page does not show

- Which Adobe programs are in use, and which other music, video and design programs the work relies on. The repositories hold almost no trace of them.
- Which site or service runs on which host. A deployment file says how something can run, not that it is running.
- Repositories that are not public.

## Related

- [Open source media tools](index.md): the tools this map connects
- [Architecture](../about/architecture.md): how the corpus reaches each project
