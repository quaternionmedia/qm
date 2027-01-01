# The standing service

`uv run qm service` keeps the [splash page](demos.md) up on one machine and adds
a shortcut called **QM** that opens it in a window of its own. The source is
`ci/service.py`, with what differs between systems in `ci/keepers.py`, and the
decision is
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
| Kept up by | the task **QM** in Task Scheduler | `~/Library/LaunchAgents/media.quaternion.qm.plist` | `~/.config/systemd/user/qm.service`, or a line in the crontab |
| The shortcut | **QM** in the Start menu | `~/Applications/QM.app` | `~/.local/share/applications/qm.desktop` |
| Everything else | `~/.qm/service` | `~/.qm/service` | `~/.qm/service` |

`~/.qm/service` holds the copy it runs from, what was installed, the icon and
the log.

- **It starts at sign-in and comes back when it ends**, within about a minute.
  `stop` is remembered, so a stopped service stays stopped at the next sign-in.
- **The copy is small.** It holds that commit alone, and of the documentation
  only the fonts.
- **On Windows it runs at the usual priority.** Task Scheduler's own default puts
  a task, and every application started from it, behind all other programs.
  `install` and `update` write it.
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

## On a small machine

The page is one Python process and needs PyYAML alone. It does nothing while
nobody has it open, and an open page that is not in front asks for nothing. A
document is read again only once its file has changed.

- **With no systemd of a person's own**, as on Alpine, cron keeps the page up. It
  is chosen where `systemctl --user` does not answer, and `--keeper cron` asks
  for it anywhere on Linux. It needs `crontab`, `flock` and `pgrep`, and cron
  running.
- **With nobody signing in**, cron starts the page with the machine. systemd does
  too once `loginctl enable-linger` has been run for the account, and
  `qm service status` says which holds.
- **With no browser**, `install` stops with the command that installs one and
  the command that carries on without: `install --no-window` keeps the page up
  and adds no shortcut. The page answers its own machine only, so another reaches it through
  a tunnel: `ssh -L 2236:127.0.0.1:2236 NAME`, and then
  <http://127.0.0.1:2236> there.
- **As the only thing on a screen**, `uv run qm app` fills it with the page.

## In WSL

Windows keeps the page up there, because it shuts down a distribution that
nothing of its own holds, and signing in starts none. A task starts the
distribution and holds it. The task and the shortcut are called
**QM (**_distribution_**)**, so they stand beside the QM of Windows itself, and
the window is a Windows browser's.

- **Give it a port of its own** where Windows has a QM too:
  `install --port 2237`. A port either side holds is refused.
- **`--keeper systemd` or `--keeper cron`** keeps it inside the distribution
  instead. The page is then there only while something else holds that up.
- **Windows reaches it by `localhostForwarding`**, which is on unless
  `.wslconfig` turns it off. `install` says so where it does not reach it.

## The window

It opens in ungoogled-chromium where that is on the machine, in a plain window
with no address bar; `--browser` chooses one of the others, which fill the
screen. Opening QM while its window is open brings that window forward on
Windows, and opens a second elsewhere.

**To come back from a link**, right-click anywhere on the page it opened. A ring
opens with **QM**, **Back**, **Forward** and **Reload** on it: click one, or hold
the button, drag to it and let go. The Menu key opens the same ring for the
arrows and Enter, a held finger does on a touch screen, and Escape closes it.
Every page but QM's own has a **← QM** button at the bottom left as well, and
where nothing answers, a page of QM's says so and leads back.

- Shift with a right-click opens the browser's own menu. So does a right-click
  where a person types, or on text they selected.
- On macOS and Linux the ring opens as the button goes down, so there it is
  clicked, not dragged to.
- Firefox and LibreWolf load no unsigned extension, so there it is Alt+Left.

The ring is [rad](../../projects/rad.md), whose core `ci/assets/window/vendor/rad.js` holds
uncut. It is an extension of this one profile: it reads no page and calls no one.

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
changes `ci/service.py` or `ci/keepers.py` checks these on the machine it changes:

1. `install --dry-run` writes nothing, and `install` writes what it listed.
2. End the page's process, whose pid `status` gives. It answers again within
   about a minute.
3. `stop`, wait longer than that, and it is still down. `start` brings it back.
4. Start another server from the page, `stop` the service, and that server
   still answers.
5. Open the shortcut twice. There is one window, and it comes forward.
6. `uninstall`, and the task, the shortcut and `~/.qm/service` are gone.
7. `install` again, sign out and in, and the page answers.

`uv run qm app --walk --browser ungoogled-chromium` drives the ring.

These are checked on Windows, in WSL as Windows keeps it, and on Linux under
cron; the last sign-in of 7 is not. The macOS files and the systemd unit are
written and read back by the tests, and nobody has run them there. Nobody has
run any of it on an ARM machine, a Raspberry Pi among them.
