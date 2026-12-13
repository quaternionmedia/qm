# Handoff — alfred walked by its users, 2026-12-10

**Stamped 2026-12-10.** alfred at the tree of `feat/sharing-the-family`
(`252f1acb`), the top of the line its sculpting pull requests make; the
formatting commit above it changes no behaviour. Every figure on this page was
true of that tree on one development stack and nowhere else; re-derive one
before acting on it.

**What this is.** Phases 1 and 4 of
[`../design-review-runbook.md`](../design-review-runbook.md), with the areas
fitted to users in place of directories: each area is one persona driving the
running editor through its pages, on the journeys of alfred's
`docs/journeys.md`, and returning the runbook's finding shape. No code was
changed. The findings are triaged below into workstreams; each workstream is
one pull request, or a short stack, in alfred. A row comes off when its pull
request lands, and the page is deleted when no row is left.

**What was not in reach.** The stack skips sign-in, so the account and
anonymous journeys were not walked. A title cannot be drawn on that stack, so
no render of a titled timeline was judged, only what the page says when one
fails. Nothing ran on a real phone: the phone persona is a touch browser at a
phone's size.

---

## 1. The personas

| Persona | Screen | Journeys |
|---|---|---|
| `newcomer` | 1366 by 768 | The editor in one look; A first video; Your own footage; Arrange and title; Coming back; Saving. Guessed each step from the page before reading it |
| `captioner` | 1440 by 900 | Captions and cutting by words, on a two-voice recording made for the walk, since alfred's demo files carry no sound track |
| `producer` | 1920 by 1080 | From a long recording; From a form |
| `phone` | 375 by 812 by touch, then rotated, then 768 by 1024 | On a phone, with Captions and cutting by words and Arrange and title reached from it; The editor in one look; Coming back; Saving; When something goes wrong; with every control measured |
| `keyboard` | 1280 by 800, no pointer | Your own footage, Arrange and title, Saving, and Render and deliver by keys alone, with the accessibility tree read; then When something goes wrong, by the mistakes a person makes |

Each persona's whole return is beside this page, one file each, in
[`alfred-user-walk/`](alfred-user-walk/): `objective_fit`, `metrics`, a
verdict, every finding with its evidence, impact, recommendation, files and
risk, and the keep list. `area:id` is the join key between those files and the
tables here. Three fields are added to the runbook's shape: `category`, the
`journey` a finding belongs to, and `confidence`, which says how many times the
persona saw it. A screenshot or script named in an evidence field was kept on
the stack that ran the walk and is not in this repository; the steps in the
field are what reproduces the finding.

## 2. Verdict

The parts that do arithmetic are right. A cut lands on the words selected,
undo in the transcript restores timeline, words and captions together, a
reload inside the save window offers the edit back, the address restores
project and stage, and a touch drag moves and trims. The line under the rail
named the right next step at every step for the newcomer and on the phone. It
misled the keyboard user, with another project's failed render, and the
producer, offering Edit for a project made from its form. The captioner's
return does not mention it.

What fails is around them, and five things were met by more than one persona
from different directions:

- **The save indicator is out of view** on a phone and on a 1366 by 768
  laptop, so a failed save leaves nothing on screen once its toast has gone.
- **A caption's text field is a few letters wide** in the default desktop
  layout and on a phone.
- **Play, seek, speed and zoom are icons, not controls**: no role, no name, no
  tab stop.
- **The timeline has no undo and no way to remove a clip**, and autosave makes
  a slip permanent within a second.
- **A failed render's row prints an exception**, cut short or carrying the
  server's file path, where the line under the rail says the row says why.

Two findings are faults in the sculpting work itself. A drag across two words
selects a line more when the hint above the transcript is in view, because the
hint is swapped for a shorter one as the selection starts and the words move
under the pointer; `website/src/panels/Transcript.js` swaps the text on
`Transcript.selection`. And a second sculpt run removes the first run's cues
from the source while its drafts stay listed; `mark_source` in
`alfred/core/utils/drafts.py` replaces the drafts' cues with the latest run's.

## 3. Decisions a person takes

Each is a rule a persona met as a loss. All are decided, and each waits only
on its pull request:

| Decision | Rule | Finding |
|---|---|---|
| A later sculpt run keeps earlier runs' cues | every draft still listed keeps its cue on the source; a cue goes when its draft is dropped | `producer:run-replaces-earlier-drafts-cues` |
| A cut rewrites a caption from the words it has left | the page says how many captions a cut rewrote and how many it removed; undo puts the typed text back | `captioner:caption-correction-lost-on-cut` |
| A save from an older copy of a project is refused, with an override | a save names the revision it read; the server leaves a project saved since as it is, and the page offers the saved timeline or saving over it | `keyboard:two-tabs-last-write-wins-silently` |
| Every timeline tool is worked from the keyboard | the chosen tool acts on the clip under the playhead by two keys, a short drag left or right; Move reorders and removes; `docs/tools.md` lists the keys | `keyboard:edit-tools-need-a-pointer` |
| A project is renamed and deleted from the page | one button on its row opens its name to retype, and a delete that asks first; a rename writes the name alone, and a delete leaves the project's drafts and renders | `newcomer:no-rename-no-delete-project` |
| Drop asks first, and a dropped draft is made again | Drop names how many drafts go and waits for a yes; the source lists what it keeps of each dropped draft, and Make again cuts one from the same spans under its name and id, without the edits made to it | `producer:drop-has-no-way-back` |
| A later run numbers its drafts on | each title counts on its own, on from the highest number its source's drafts of that title carry, held or dropped, so no two drafts of one source share a name and a title's numbers run without a gap | `producer:draft-names-repeat` |
| A topic titles a draft only when the draft says it | the strongest topic over a stretch whose every word is spoken there is its title; a stretch that says none keeps its recipe's name | `producer:title-names-a-word-not-in-the-draft` |

## 4. Order

By what a user loses, then by how many personas met it.

1. **D**, the drag and the caption field first: the drag is a fault in work
   that is open as pull requests now, and fails the browser test of a drag
   across words on a development machine, where it selects a word more, while
   CI passes it.
2. **A**: a save the user cannot see fail.
3. **E**, the cues and the names first.
4. **G** and **B**.
5. **C** and **F**, each a sweep.
6. **H** and **I**.

## 5. What this page does not establish

- Every finding is one persona's reproduction, by a script it kept, on one
  stack. The last column of each table says what was checked a second time
  for this page, and how; an empty cell is the persona's word alone.
- `phone:inputs-under-16px-font` is inferred: the browser used does not zoom
  on focus, so the zoom was not seen.
- `phone:transcript-hint-is-desktop` is inferred from the hint's words:
  cutting words by touch was not tried.
- `keyboard:delete-in-use-file-500-no-answer` may be a file lock on the
  stack's operating system; the cause was not established.
- `keyboard:save-indicator-says-saved-before-it-saves` was read at fixed
  delays after an edit; the indicator says Saving… while a save waits, so its
  Saved came before the change reached the autosave or before it was drawn
  again, and which was not established.
- All personas shared one development account, so every list was longer than
  one user's would be. `keyboard:last-render-failed-is-not-this-projects` and
  `newcomer:coming-back-starts-from-nothing` are sharper there than for a
  single user.
- Severity is each persona's own, for its own user; it was not levelled
  across personas.

## 6. Findings, by workstream

### By severity and category

| Category | critical | high | medium | low |
|---|---|---|---|---|
| accessibility | 1 | 3 | 5 | 3 |
| consistency |  | 2 | 1 | 3 |
| data-safety |  | 2 | 2 | 1 |
| discoverability |  |  | 5 | 2 |
| documentation |  |  | 1 | 5 |
| error-handling |  |  | 4 | 3 |
| feedback |  | 1 | 8 | 5 |
| layout |  | 7 | 4 | 1 |

### By persona

| Persona | Fit | Journeys completed of attempted | Findings | Kept |
|---|---|---|---|---|
| `newcomer` | A newcomer who follows journeys.md reaches a downloaded video of their own footage in a few minutes, led at every step by the line under the rail. On a 1366x768 screen the panels that carry the proof of each step (the uploaded files, the save state) are cut off, and a wrong cut cannot be taken back. | 5 of 6 | 14 | 13 |
| `captioner` | Cutting by words, undo and the caption follow-through are exact and fast once a transcript exists: every cut landed on the words selected, every undo restored timeline, words and captions together. The daily work around it is slowed by the default 1440x900 layout (transcript below the fold, caption text fields about 45 px wide), by a drag that grabs a line too many while the hint is in view, and by caption corrections that a later cut silently discards. | 1 of 1 | 9 | 11 |
| `producer` | A producer gets drafts out of a transcribed recording in seconds without touching the timeline, and each draft opens as a project and leads back to its source. The drafts list then stops helping: names repeat, titles can name a word the draft does not contain, scores carry no explanation, and each new run removes the earlier drafts' marks from the source timeline. | 1 of 2 | 17 | 13 |
| `phone` | Every journey can be finished by touch at 375x812 and nothing is lost on rotation or reload, but the stage panel that holds the actual work is given 54 to 184 CSS px of an 812 px screen, almost no control reaches 44 px, and typing a caption happens in a field 26 px wide. | 6 of 6 | 11 | 11 |
| `keyboard` | A keyboard-only user can create a project, add media and a title, split, set a title's text and length, render and reach Download. They cannot move, trim, slip, slide, roll, delete or select a media clip, zoom, or use the transport buttons, and every action drops focus to the page body behind a tab order of over a hundred stops. | 3 of 4 | 18 | 12 |

### A. The save state can be trusted

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `newcomer:not-saved-below-the-fold` | At 1366x768 a failed save's Not saved and Retry sit below the visible part of the Timeline tools panel | high | fix-bug | layout | reproduced twice |  |
| `phone:save-state-below-fold` | Saved / Not saved / Retry beside the timeline is not on screen on a phone | medium | fix-bug | feedback | reproduced twice |  |
| `keyboard:two-tabs-last-write-wins-silently` | Two tabs on one project overwrite each other without a word; the losing tab goes on showing its timeline as Saved | medium | harden | data-safety | seen once |  |
| `keyboard:save-indicator-says-saved-before-it-saves` | For the first second after an edit the indicator still reads Saved | medium | fix-bug | feedback | reproduced twice |  |
| `captioner:save-to-keep-it` | After a cut the panel says 'Save to keep it.' beside a 'Saved' indicator, in a panel with no Save | low | simplify | feedback | reproduced twice |  |
| `keyboard:leaving-mid-upload-is-silent` | Reloading while a file uploads abandons it with no warning before and no trace after | low | harden | data-safety | seen once |  |

Files the personas named, unconfirmed unless checked: `website/src/Autosave.js`, `website/src/NextStep.js`, `website/src/layout/flow.scss`, `website/src/panels/Media.js`, `website/src/panels/Transcript.js`.

### B. A timeline edit can be taken back, and made without a pointer

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `keyboard:edit-tools-need-a-pointer` | Move, Trim, Slip, Slide and Dual roller can be chosen by keyboard and then cannot be used; a media clip cannot be selected, shortened or removed without a pointer | critical | rewrite | accessibility | reproduced twice |  |
| `newcomer:no-undo-on-the-timeline` | A split or a trim on the timeline cannot be undone, and a clip cannot be taken off the timeline | high | fix-bug | data-safety | reproduced twice |  |
| `newcomer:move-drop-lands-second` | Dragging the title to the front with Move leaves it second while the dragged clip is drawn at the front | medium | fix-bug | feedback | reproduced twice |  |
| `producer:drop-has-no-way-back` | Drop deletes the ticked drafts at once, with no confirmation and no undo | medium | harden | data-safety | seen once |  |
| `keyboard:playhead-steps-five-seconds-only` | The arrow keys move the playhead 5 seconds and nothing finer, so S cannot be aimed and short clips cannot be landed on | medium | simplify | accessibility | reproduced twice |  |
| `newcomer:time-readout-drops-a-zero` | The time readout shows 0:9.36 between nine and ten seconds | low | fix-bug | consistency | reproduced twice |  |
| `keyboard:invalid-duration-reverts-silently` | A title's Duration typed as 0, -3, empty or letters snaps back without a word; 99999 is accepted | low | harden | feedback | seen once |  |

Files the personas named, unconfirmed unless checked: `docs/tools.md`, `website/src/Tools.js`, `website/src/lanes/Lanes.js`, `website/src/layout/workspace.js`, `website/src/panels/Sculpt.js`, `website/src/panels/Transcript.js`.

### C. Controls are controls: names, roles and focus

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `keyboard:transport-zoom-render-icons-are-not-controls` | Play, start, end, back 5s, forward 5s, speed, zoom in, zoom out, the seek bar and the timeline's render icon have no role, no name and no tab stop | high | fix-bug | accessibility | reproduced twice | source read |
| `keyboard:clips-invisible-to-assistive-technology` | The timeline exposes clips as bare paragraphs: no role, no selection state, no position, and the timeline itself is a focusable div with no role or name | high | fix-bug | accessibility | reproduced twice |  |
| `keyboard:focus-falls-to-body` | Focus is dropped to the page body after most actions, and the way back is the whole tab order | high | fix-bug | accessibility | reproduced twice |  |
| `newcomer:transport-controls-are-not-buttons` | Play, rewind, speed and zoom are bare icons: not buttons, not focusable, named only by tooltip | medium | harden | accessibility | reproduced twice | source read |
| `keyboard:unnamed-icon-buttons-and-identical-download-buttons` | Each project's two icon buttons are named 'edit' and 'video_call'; every render's buttons are named just 'Download' and 'Deliver'; the draft toggle is 'chevron_right 1 draft' | medium | fix-bug | accessibility | reproduced twice |  |
| `captioner:zoom-buttons-unnamed` | The timeline's zoom buttons have no title or label | low | fix-bug | accessibility | seen once | source read |
| `keyboard:toasts-not-announced` | 'Too close to the start or end of a clip to cut there' is a toast with no role or live region | low | fix-bug | accessibility | reproduced twice |  |

Files the personas named, unconfirmed unless checked: `website/src/Draft.js`, `website/src/Preview.js`, `website/src/Scale.js`, `website/src/Tools.js`, `website/src/lanes/Lanes.js`, `website/src/layout/PanelsMenu.js`, `website/src/layout/workspace.js`, `website/src/panels/Media.js`, `website/src/panels/Projects.js`, `website/src/panels/Tools.js`, `website/src/panels/Viewer.js`.

### D. Words and captions

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `captioner:drag-hint-swap-shifts-words` | Starting a drag swaps the hint for a shorter one, the words jump 18 px, and the drag selects a line too many | high | fix-bug | layout | reproduced twice | source and screenshot read; its browser test fails at the stamped tree |
| `captioner:caption-correction-lost-on-cut` | A caption's typed correction is discarded without notice when a word inside it is cut | high | harden | data-safety | reproduced twice |  |
| `captioner:caption-text-field-too-narrow` | At 1440x900 each caption's text field is about 45 px wide and shows four letters a line | high | fix-bug | layout | reproduced twice | source read |
| `phone:caption-text-field-26px` | On a phone the caption text field is 26 px wide and the Delete button overlaps it | high | fix-bug | layout | reproduced twice | source and screenshot read |
| `captioner:transcript-below-the-fold` | After transcription the Transcript tab shows no transcript: the words start under five blocks of notes | medium | simplify | layout | reproduced twice |  |
| `captioner:named-by-sound-still-unknown` | 'Named 55 words by the sound: A 15, B 40' leaves three of four paragraphs labelled Unknown | medium | fix-bug | feedback | seen once | source read |
| `captioner:revealed-word-splits-paragraph` | A word brought back by trimming the clip longer returns as its own Unknown paragraph | low | fix-bug | consistency | seen once |  |
| `captioner:orphan-caption-no-merge` | Transcription leaves a two-word, 0.7 s caption and the Captions tab has no way to join it to its neighbour | low | simplify | discoverability | seen once |  |
| `phone:transcript-hint-is-desktop` | The transcript's selection hint names mouse and keyboard gestures only | low | document | documentation | inferred |  |

Files the personas named, unconfirmed unless checked: `website/src/ClipWindow.js`, `website/src/captions/captions.scss`, `website/src/captions/transcript.js`, `website/src/panels/Captions.js`, `website/src/panels/Transcript.js`.

### E. Drafts can be told apart and read

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `producer:run-replaces-earlier-drafts-cues` | A sculpt run that makes drafts removes every earlier draft's cue from the source, while the earlier drafts stay listed | high | fix-bug | consistency | reproduced twice | source read |
| `producer:draft-names-repeat` | Drafts of one source carry identical names | high | fix-bug | consistency | reproduced twice |  |
| `producer:recipe-editor-shows-windows-on-every-step` | Copy on a built-in recipe opens the editor with every step's operation shown as 'windows' | medium | fix-bug | feedback | reproduced twice | screenshot read |
| `producer:fewer-drafts-than-asked-is-not-explained` | Asking for 25 and getting 2, or 0, is reported as a green 'Done' with the reason last or absent | medium | simplify | feedback | reproduced twice |  |
| `producer:scores-unreadable-without-docs` | A draft's numbers carry no explanation on the page | medium | document | discoverability | reproduced twice |  |
| `producer:title-names-a-word-not-in-the-draft` | A draft's title can be a topic word the draft does not contain, and an untitled draft is not marked as such | medium | fix-bug | feedback | seen once |  |
| `producer:labeller-run-shows-no-progress` | A recipe that asks the labeller sits on one sentence for a minute and a half for two drafts | medium | speed-up | feedback | seen once |  |
| `producer:tall-draft-previews-wide` | A Quotes draft renders 1080x1920 but opens in a 16:9 viewer | medium | fix-bug | consistency | reproduced twice |  |
| `producer:transcribe-is-hidden-behind-go-to-edit` | Sculpt sends an untranscribed project to Edit, where no Transcribe control is in view | medium | simplify | discoverability | seen once |  |
| `producer:opened-draft-does-not-say-which` | A draft open on Edit does not show its own name, span or scores | low | simplify | feedback | reproduced twice |  |
| `producer:durations-printed-as-raw-floats` | The Projects panel prints a draft's length as 21.740000000000002s | low | fix-bug | consistency | reproduced twice | source read |
| `producer:deleted-recipe-leaves-draft-row-unnamed` | After a recipe is deleted its drafts show no recipe, where the docs say they keep naming it | low | document | documentation | seen once |  |

Files the personas named, unconfirmed unless checked: `alfred/core/utils/drafts.py`, `alfred/core/utils/labeller.py`, `docs/drafts.md`, `website/src/NextStep.js`, `website/src/panels/Projects.js`, `website/src/panels/Render.js`, `website/src/panels/Sculpt.js`, `website/src/panels/Viewer.js`.

### F. Short and narrow screens

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `newcomer:media-list-hidden-after-upload` | At 1366x768 the Media panel shows none of its files: an upload changes only a count | high | fix-bug | layout | reproduced twice |  |
| `phone:stage-panel-letterbox` | The stage panel gets 54-184 px of an 812 px phone screen; lists and the transcript are read through a slot | high | rewrite | layout | reproduced twice |  |
| `phone:landscape-panels-25-to-75px` | Rotated to landscape (812x375) the panels are 25-75 px tall and the first screen is chrome | high | fix-bug | layout | seen once |  |
| `newcomer:new-title-lands-off-screen` | A template added to a 9-second timeline lands almost wholly off the timeline's right edge | medium | simplify | discoverability | reproduced twice |  |
| `producer:sculpt-panels-too-small-at-1080p` | At 1920x1080 the Drafts panel shows three and a half drafts and the Recipes panel one recipe | medium | simplify | layout | reproduced twice |  |
| `phone:touch-targets-under-44` | Nearly every control used in the journeys is under 44 px in one dimension | medium | harden | accessibility | reproduced twice |  |
| `phone:zoom-clipped-to-9px` | The timeline zoom bar shows 4-17 px of its 38 px buttons | medium | fix-bug | layout | reproduced twice |  |
| `phone:title-settings-open-offscreen` | A title's settings open below the fold of the viewer, and the docs say they are beside it | medium | fix-bug | discoverability | reproduced twice |  |
| `phone:inputs-under-16px-font` | Every text field is 12.8-13.6 px, which makes iOS Safari zoom the page on focus | medium | harden | accessibility | inferred |  |
| `phone:small-text-on-timeline` | Lane labels and ruler ticks are 9.6-9.9 px; draft and deliver metadata 11.5 px | low | harden | accessibility | reproduced twice |  |
| `phone:unrenderable-preview-overflows` | The viewer scrolls sideways when a template preview cannot be drawn | low | fix-bug | layout | reproduced twice |  |

Files the personas named, unconfirmed unless checked: `docs/journeys.md`, `website/src/TemplateParams.js`, `website/src/captions/captions.scss`, `website/src/lanes`, `website/src/lanes/lanes.scss`, `website/src/layout`, `website/src/layout/flow.scss`, `website/src/panels/Media.js`, `website/src/styles/editor.scss`, `website/src/styles/menu.scss`, `website/src/styles/stages.scss`.

### G. A failure is said plainly, where it can be seen

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `keyboard:upload-messages-below-the-fold-and-silent` | An upload's refusal and the 'Replace it / Keep it' question are written where the Media panel has scrolled past, with no live region | high | fix-bug | feedback | reproduced twice |  |
| `newcomer:failed-render-reason-truncated` | A failed render's row ends at 'because of the following error:' and its Download says 'Not finished yet' | medium | fix-bug | error-handling | seen once |  |
| `producer:form-preview-control-is-a-text-field` | The form's preview control is a text field, and the form's last rows collide | medium | fix-bug | layout | seen once |  |
| `keyboard:non-media-file-accepted-by-extension` | A text file renamed .mp4 is 'added to the library', goes on the timeline as five seconds of black, and only the render says anything | medium | harden | error-handling | reproduced twice |  |
| `keyboard:failed-render-shows-raw-exception-and-server-path` | A failed render's row prints the exception text, including the server's directory path | medium | fix-bug | error-handling | seen once |  |
| `keyboard:delete-in-use-file-500-no-answer` | Deleting a library file that is on the open timeline answers 500, and the page reports 'no answer' out of view | medium | fix-bug | error-handling | reproduced twice |  |
| `newcomer:silent-clip-audio-422` | Every silent clip on the timeline costs a 422 and a console error, and the Audio lane stays blank without a word | low | harden | feedback | reproduced twice |  |
| `producer:silent-clip-sound-asked-on-every-load` | Every load of a project with a silent clip logs a 422 for that clip's sound | low | harden | error-handling | reproduced twice |  |
| `keyboard:last-render-failed-is-not-this-projects` | The line under the rail says 'The last render failed; its row says why. Go to Edit' for a project that has never rendered | low | fix-bug | feedback | seen once |  |
| `keyboard:title-preview-422-blames-the-users-data` | When a title's preview answers 422 the page says the clip's fields are wrong | low | document | error-handling | reproduced twice |  |

Files the personas named, unconfirmed unless checked: `alfred/core/routes/media.py`, `alfred/core/routes/preview.py`, `website/src/Form.js`, `website/src/NextStep.js`, `website/src/ProjectForm.js`, `website/src/lanes`, `website/src/panels/Media.js`.

### H. The projects list

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `newcomer:no-rename-no-delete-project` | A project cannot be renamed or removed from the page | medium | simplify | discoverability | reproduced twice |  |
| `newcomer:coming-back-starts-from-nothing` | The bare address forgets the last project, and the newest project is last in the list | low | simplify | discoverability | seen once |  |
| `keyboard:project-name-unbounded-and-silent-when-empty` | A project name has no length limit, and an empty one disables Create without saying why | low | harden | error-handling | reproduced twice |  |

Files the personas named, unconfirmed unless checked: `website/src/panels/Projects.js`.

### I. The pages and the documentation agree

| Finding | What | Severity | Kind | Category | Seen | Checked here |
|---|---|---|---|---|---|---|
| `newcomer:docs-links-404` | How? and User documentation open a 404 on this server | medium | fix-bug | documentation | reproduced twice |  |
| `newcomer:guide-says-four-stages` | guide.md names four stages; the rail has five, and Sculpt is not in the guide at all | low | document | documentation | reproduced twice | source read |
| `newcomer:added-line-is-above-the-list` | The 'added — clip N on the timeline' line is above the Media list, not under it, and scrolled out of sight | low | document | documentation | reproduced twice |  |
| `producer:docs-where-the-run-line-and-the-cookbook-are` | The journey places things where the page does not, and the cookbook is not about recipes | low | document | documentation | seen once |  |

Files the personas named, unconfirmed unless checked: `docs/guide.md`, `docs/journeys.md`, `website/e2e/cookbook.js`, `website/src/panels/Media.js`.

### Keep

**`newcomer`**

- The line under the rail: one sentence and one button for the next stage, changing with the project's state (Start here, N clips, Rendering, Done, The last render failed).
- Source outlined with a dashed line when no project is open.
- New project: the name field takes focus, Enter creates, the project opens empty and its row moves to the top while open.
- Choosing a file or a template appends it and moves the playhead to it; the stage line counts the clips.
- Autosave: Saving… then Saved within about a second of every change, with a tooltip saying what it means.
- The restore offer after leaving inside the save window: it says when, how many clips, that the saved timeline is showing, and Restore them saves at once.
- Automatic retry after a failed save (9 s after the connection returned in one run, not yet at 12 s in another) and Retry both saved the edit.
- The address carries project and stage; reload, Back and Forward land where expected, and the last render size is kept per project.
- Render to Deliver hand-over: Queue render moves to Deliver, the row follows to rendered, Download saved a file named for the project and size.
- Render size line saying where the size came from (the viewer's frame, as typed, last rendered at).
- Space plays and pauses; a press on a clip or a lane with Time seeks there.
- Panels menu: a panel closed by its x came back from it.
- Empty-state sentences in the viewer, Template settings and Render panels that say what to do instead of showing nothing.

**`captioner`**

- A file with no sound track is refused in two seconds, in both panels, in words: 'Transcription failed: none of the timeline's clips has a sound track, so there is nothing to transcribe' (s03-04-after-transcribe.png). A file with a sound track and no speech was not tried.
- With the layout still, a drag selects exactly the words dragged across, forwards, backwards and across paragraphs; struck-through words, Cut's count and the cut always agreed (s06.js, s08.js, s10.js, s12.js).
- Cut's label says how many words and how long before anything is cut; Delete, Backspace and the Cut button all do the same thing.
- Ctrl+Z and Undo restore timeline, words and captions together, re-select the words, and work after the cut has saved itself; two cuts were undone in order (s12.js).
- Captions follow a cut exactly: text rewritten, later captions moved up by the cut's length, and back again on undo (s12.js).
- Double-click selects one word, click then shift-click a run, triple-click a paragraph, Ctrl+A everything, Escape lets go; a plain click moves the playhead to the word.
- Upload of a WAV and its transcription (18 s for 27 s of speech) need no explanation; the job line says how many segments were heard.
- The style controls redraw the caption over the viewer at once (size, position, alignment, colour), and Save stays unavailable with 'Fix the captions marked in red first' while a caption 'Ends before it starts'.
- The Trim tool on the Text lane shortens a caption and the Captions tab shows the new end at once (1.66 to 1.26, s15.js).
- Trimming a clip longer brings its cut words back from the source project's words (59 to 60, s16.js).
- Names typed on a paragraph's label are saved, coloured, counted in the reading, and survive a reload.

**`producer`**

- Adding a file that was already heard puts its words on the timeline at once, and the line under the rail says 'transcribed' and offers Next: Sculpt.
- Transcribing a timeline with no sound fails in two seconds with 'none of the timeline's clips has a sound track, so there is nothing to transcribe'.
- The Sculpt button is disabled with its reason as its title and in the panel while there is no transcript.
- Built-in recipes finish in under four seconds, and the job line goes Queued, Running, Done with a count.
- A draft opens on Edit as a project with its captions and words moved into it; 'Open the source' and the browser's back button both return to the source on Sculpt.
- The cue's title on the timeline gives the span, the topic, the category and the scores in one hover.
- Check in the recipe editor shows the server's refusal beside the step it names ('step 2 (dialogue): weight: 99.0 is above 10') and 'Checked: the recipe can run.' when it can.
- Each step in the recipe editor carries a one-sentence description, and each parameter's placeholder and title give its default and its range.
- Save as mine lists the recipe, ticks it and unticks the rest, so the next Sculpt runs what was just written.
- The Drop button counts what is ticked ('Drop 2') and its title says the cues go too.
- The Projects panel groups a source's drafts under it, collapsed, with a count.
- 'Open in looksatwords' on the Transcript panel opens the same reading in a new tab, and the topic chips play from the first moment a topic is live.
- A form project says 'Announcement is made from its form' with Go to Render, and a failed preview or render says why in the page.

**`phone`**

- Touch drags with the Move and Trim tools: one drag reordered two clips and one trimmed 3 s to 2 s, each saved by PUT 200 (s06.js).
- Time tool: a swipe scrolls the timeline and a tap puts the playhead exactly where tapped (tap at x=213 -> 0:04.00).
- Rotation keeps everything: stage, switch, tool, playhead, typed-but-unsaved caption text and the Unsaved changes flag survived 375x812 -> 812x375 -> 375x812 (s13.js).
- The address restores project and stage in a fresh browser, with clip order, trim, title text and captions as left (s14.js).
- Leaving within a second of an edit: the reload offers "Restore them / Discard" above the panels, says what and when, and Restore puts the edit back and saves it (14a-after-quick-reload.png).
- A failed save raises a red toast naming the cause, and saves by itself when the connection returns.
- The line under the rail: it named the open project, counted clips, and offered the next stage at every step.
- New project on a phone: + opens a name field with Create and Cancel in place, Create is disabled until a name is typed, and the project opens selected at the top of the list.
- The "Title template added — clip 3 on the timeline" confirmation line.
- No page-level horizontal scroll at 375, 812 or 768 wide; document width equals the viewport on every stage.
- The library Delete has a yes/no step before deleting (read in website/src/panels/Media.js; not tapped, the library is shared).

**`keyboard`**

- Focus rings are visible on every control that takes focus (white ring on buttons and fields, orange on tools and panel tabs): s02-02-focus-new-project.png, s04-03-move-chosen.png.
- The Panels menu: aria-haspopup/expanded, role=menu and menuitem, arrows, End, Enter, and Escape returns focus to the button; choosing a panel focuses its tab; Reset layout returns focus to the button.
- Panel tab strips: one tab stop each, Left/Right between tabs, Enter or Space to show; aria-selected set.
- Tool buttons have names and aria-pressed; Space straight after choosing a tool does not start playback, as docs/tools.md says.
- S, arrows, Home, End and Space are not taken while typing: 'Keyboard s title' typed into a title did not split anything.
- Reload mid-edit: the saved timeline shows, and a role=status line near the top offers 'Restore them' / 'Discard', ten Tab presses in; Restore put the split back and saved it.
- Queue render pressed twice in 60 ms sent one POST /render; the editor moved to Deliver and the row went to rendered.
- The same file chosen twice asks 'Replace it / Keep it' instead of overwriting; a file on the open timeline asks 'It is on this timeline. Delete it?' before deleting.
- Markup in a project name is shown as text everywhere it appears.
- The browser's back button steps through stage and project without losing edits; the address names project and stage.
- Upload progress shows the file's name and a percentage in the drop zone.
- The line under the rail is role=status and says where the project stands after each addition ('… 3 clips. Add more, or arrange them.').
