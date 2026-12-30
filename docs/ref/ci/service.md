# The standing service

`uv run qm service` keeps the [splash page](demos.md) up on one machine and adds
a shortcut called **QM** that opens it in a window of its own. The source is
`ci/service.py`, and the decision is
`records/DRAFT-a-standing-service-is-kept-by-the-operating-system.md`.

```sh
uv run qm service install --dry-run   # everything it would write, and write nothing
uv run qm service install             # keep the page up, and add the shortcut
uv run qm service status              # what is installed, and whether the page answers
uv run qm service stop                # end it, and leave it ended until `start`
uv run qm service update              # move it to its ref's newest commit
uv run qm service uninstall           # take away everything `install` wrote
```

None of it needs an administrator.

## What it writes

| | Windows | macOS | Linux |
|---|---|---|---|
| Kept up by | the task **QM** in Task Scheduler | `~/Library/LaunchAgents/media.quaternion.qm.plist` | `~/.config/systemd/user/qm.service` |
| The shortcut | **QM** in the Start menu | `~/Applications/QM.app` | `~/.local/share/applications/qm.desktop` |
| Everything else | `~/.qm/service` | `~/.qm/service` | `~/.qm/service` |

`~/.qm/service` holds the copy it runs from, what was installed, the icon and
the log.

- **It starts at sign-in and comes back when it ends**, within about a minute.
  `stop` is remembered, so a stopped service stays stopped at the next sign-in.
- **It runs from a copy at one commit**, `origin/main`'s unless `--ref` names
  another, so a branch switched in a clone never reaches it. `update` asks the
  host for what is new and moves the copy. One that does not come up goes back.
  `update --ref` follows another ref from then on.
- **The page shows the clones a person works in**, those beside the clone it was
  installed from. `--clone` names another.
- **Only the page is started.** Every other server waits for its button.
- **What is not its own is left alone.** It refuses to install over a shortcut
  or a task of the same name, or on a port something already holds.
- **Close the window before `update` or `uninstall`.** It runs from the same
  copy, so both refuse while it is open, and change nothing.
- **A page started by hand has its port.** The service stands aside until it
  ends, and `status` says so.

## The window

It opens in ungoogled-chromium where that is on the machine, in a plain window
with no address bar; `--browser` chooses one of the others, which fill the
screen. Opening QM while its window is open brings that window forward on
Windows, and opens a second elsewhere.

The browser has a profile of its own, shared with nothing
([The way in](demos.md#the-way-in)). A browser unpacked by hand does not update
itself, so `status` prints its version.

## Finding it by typing

The shortcut's whole name is **QM**, so typing `qm` in the Start menu, Spotlight
or the applications menu matches it exactly. A search may take a minute to
notice a new shortcut. Where something else is still first, open QM from the
results once or twice: each system puts first what is opened most.

## Putting it on a key

Nothing sets a key, since a key is taken from every other program. To choose
one:

**Windows**

1. Press the Windows key and type `qm`.
2. Right-click **QM** and choose **Open file location**.
3. In the folder, right-click **QM** and choose **Properties**.
4. Click in **Shortcut key**, press the letter `Q`, and Windows fills in
   `Ctrl + Alt + Q`.
5. Choose **OK**.

The shortcut has to stay in the Start menu or on the desktop for its key to
work. `qm service update` keeps the key. On a keyboard whose AltGr key types
characters, `Ctrl + Alt` is the same as AltGr, so choose a letter AltGr does
nothing with. To take the key away, press Backspace in the same box.

**macOS**

1. Open **Shortcuts** and make a new shortcut.
2. Add the action **Open App** and choose **QM**.
3. Open the shortcut's details and choose **Add Keyboard Shortcut**.
4. Press the keys to use.

**Linux**

- **GNOME**: Settings, Keyboard, View and Customize Shortcuts, Custom Shortcuts.
  Add one called `QM` with the command `gtk-launch qm`, and press the keys.
- **KDE Plasma**: System Settings, Shortcuts, add the application **QM**, and
  give it a key.

## Checking one that is installed

No test registers anything with an operating system. A person or a session that
changes `ci/service.py` checks these on the machine it changes:

1. `install --dry-run` writes nothing, and `install` writes what it listed.
2. End the page's process, whose pid `status` gives. It answers again within
   about a minute.
3. `stop`, wait longer than that, and it is still down. `start` brings it back.
4. Start another server from the page, `stop` the service, and that server
   still answers.
5. Open the shortcut twice. There is one window, and it comes forward.
6. `uninstall`, and the task, the shortcut and `~/.qm/service` are gone.
7. `install` again, sign out and in, and the page answers.

These are checked on Windows. The macOS and Linux files are written and read
back by the tests, and nobody has run them on those systems.
