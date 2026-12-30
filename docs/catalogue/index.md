# Open source media tools

People who make shows, music and video should be able to run their work on open source tools that connect to each other. Quaternion Media builds a tool where there is a gap. Where a community project already does the job well, it is better to use that project, recommend it and contribute to it.

This page lists both kinds. The [systems map](systems-map.md) shows how they connect, and what they are built with.

## Four sets of tools

| Set | What it covers | Connects through |
|---|---|---|
| Run a show | Scripts, cues, lighting, LEDs and stage control | OSC, MIDI, sACN, Art-Net |
| Play live | Looping, tempo, synth rigs and controllers | MIDI, OSC |
| Read and rehearse | Sheet music and transcription | MIDI files, HTTP |
| Edit video | Browser editing and automatic rendering | HTTP, Python packages |

Open protocols are what let one tool in a set be swapped for another.

## Tools made here

**Released** means a version is published. **In development** means expect rough edges. **MIT declared** means the package metadata says MIT and the default branch has no licence file.

| Tool | What it does | State | Licence |
|---|---|---|---|
| [Alfred](../projects/alfred.md) | **The core tool.** Edits video in the browser, phones included, on a server its user runs. Cutting by transcript, captions and rendering are on its development branches, not on its default branch yet | In development | MIT declared |
| [Otto](../projects/otto.md) | Renders video from Python; the engine behind Alfred | Released | MIT declared |
| [ShowRunner](../projects/ShowRunner.md) | Puts scripts, cues and stage management in one place, extended by plugins | Released | Not stated |
| [ShowEos](https://github.com/quaternionmedia/ShowEos) | Connects ShowRunner to ETC Eos lighting desks | In development | Not stated |
| [TheatreMix-python](../projects/TheatreMix-python.md) | Connects ShowRunner to TheatreMix | Released | Not stated |
| [uPhonor](../projects/uPhonor.md) | Live audio and MIDI looper for Linux | Released | MIT declared |
| [qMetronome](../projects/qmetronome.md) | Android metronome with set queues, MIDI clock and Nothing Phone glyphs | Released | AGPL-3.0 or later |
| [Wave of Hormuz](../projects/waveofhormuz.md) | Oscillator module for VCV Rack 2 | Released | MIT |
| [Carlos](../projects/carlos.md) | Sketches a hardware synth rig and its cabling in the browser | In development | MIT |
| [loopwall](../projects/loopwall.md) | Builds a video wall from the loops a performer records | In development | MIT declared |
| [Leo](../projects/leo.md) | Shows sheet music in the browser | In development | MIT declared |
| [Joe](../projects/joe.md) | Turns a recording into notes on a piano roll | In development | MIT |

A tool whose licence is not stated cannot safely be reused by anybody else until its authors choose one.

## Community tools to use

Each of these comes first for the job named. A recommendation says the tool is maintained and fits the job; it does not say it has been tested with the tools above.

| Job | Tool | Why | Licence |
|---|---|---|---|
| Control LED strips | [WLED](https://github.com/wled/WLED) | Runs on an ESP32 and takes [sACN and Art-Net](https://kno.wled.ge/interfaces/e1.31-dmx/) from a lighting desk | EUPL-1.2 |
| Build a MIDI or OSC controller | [OpenDeck](https://github.com/shanteacontrols/OpenDeck) | Set up in the browser, with no firmware to write | Apache-2.0 |
| Control a show from a tablet or phone | [Open Stage Control](https://framagit.org/jean-emmanuel/open-stage-control) | Custom control panels for OSC and MIDI | GPL-3.0 |
| Link show software and sensors | [Chataigne](https://github.com/benkuper/Chataigne) | A central hub for timelines, devices and other programs | GPL-3.0 |
| Read and write scripts in code | [screenplay-tools](https://github.com/wildwinter/screenplay-tools) | Handles Fountain and Final Draft files; ShowRunner uses it | MIT |

Also worth knowing:

- [DigiScript](https://github.com/dreamteamprod/DigiScript) (GPL-3.0): live scripts and cues shared across a production team.
- [Sheetopia](https://github.com/juho05/sheetopia) (MPL-2.0): a sheet music library with optional self-hosted sync.
- [MuseScore Studio](https://github.com/musescore/MuseScore): music notation.
- [Basic Pitch](https://github.com/spotify/basic-pitch) (Apache-2.0): turns audio into MIDI.
- [MoviePy](https://github.com/Zulko/moviepy) (MIT): video editing in Python, used by Otto.
- [PiKaraoke](https://github.com/vicwomg/pikaraoke) and [Karaoke Eternal](https://github.com/bhj/KaraokeEternal): self-hosted karaoke.

## More from the same developers

When a community tool replaces one made here, everything else its developers publish is indexed too. Teams that make one good tool often make more that fits. These are the media-related highlights.

| Developer | Also makes |
|---|---|
| [WLED project](https://github.com/wled) | A [browser installer](https://github.com/wled/WLED-WebInstaller), [documentation](https://github.com/wled/WLED-Docs) and an [example add-on](https://github.com/wled/wled-usermod-example) to start from |
| [Shantea Controls](https://github.com/shanteacontrols) (OpenDeck) | The [OpenDeck configurator](https://github.com/shanteacontrols/OpenDeckUI), which runs in the browser |
| [Jean-Emmanuel](https://framagit.org/jean-emmanuel) (Open Stage Control) | [Mentat](https://framagit.org/jean-emmanuel/mentat), a hub for running OSC and MIDI software together; [loop192](https://framagit.org/jean-emmanuel/loop192), a minimal live MIDI looper; [seq192](https://framagit.org/jean-emmanuel/seq192), a MIDI sequencer; [ardour-control](https://framagit.org/jean-emmanuel/ardour-control), an OSC surface for Ardour |
| [Ben Kuper](https://github.com/benkuper) (Chataigne) | [LeGrandMechantLoop](https://github.com/benkuper/LeGrandMechantLoop), a modular live looper; [Blux](https://github.com/benkuper/Blux), stage lighting control; [BenTo](https://github.com/benkuper/BenTo), light props; an [Eos module](https://github.com/benkuper/EOS-OSC-Chataigne-Module) and a [VLC module](https://github.com/benkuper/VLC-Chataigne-Module) for Chataigne |
| [Ian Thomas](https://github.com/wildwinter) (screenplay-tools) | [Dink](https://github.com/wildwinter/dink), dialogue production for Ink stories; [game-subtitles](https://github.com/wildwinter/game-subtitles); [storylet-framework](https://github.com/wildwinter/storylet-framework) |

## Take part

- **Use a tool.** Try one on a real show, set or edit, and open an issue on its repository about what got in the way.
- **Connect a tool.** Software that speaks OSC, MIDI, sACN or Art-Net can work beside these. Open an issue saying what it would take.
- **Add a tool.** Suggest an open source media project that belongs here, with the job it does and who maintains it, in [an issue on this repository](https://github.com/quaternionmedia/qm/issues).
- **Look after a set.** Each set is best shaped by the people who use it most.

## Related

- [Systems map](systems-map.md): how these tools connect, and what they are built with
- [The performing family](../families/performing.md): every repository a show uses, by what it drives
