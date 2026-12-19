# The bench checklist: the Ender 3, the ESP32 and the router, for real

This checklist is run by hand on the real Ender 3, a real ESP32 devkit and the AnoleX
router. No test flashes a board or moves a machine.

Tick each box as it passes. When a box fails, note the time and the port, and download
the board's log with the Machine's `⤓`.

Every box after *Prepared, nothing plugged in* assumes it passed.

> [!CAUTION]
> **Safety.** Stay at the printer while anything heats or moves. Keep a hand near the
> printer's own power switch. It is faster than the page's ⏹ E-STOP, which never asks.
> Heat and move only with the bed clear and nothing printing from the printer's own SD
> card. [The README's caution](../../../README.md) says the rest, and that the code comes
> with no warranty and no liability.

## Setting up

- [ ] Run `uv sync`, then `uv run apothecary check`. OpenSCAD, the slicer and the
      firmware toolchains each say what is installed.
- [ ] Install what is missing, with the network up:
      `uv run apothecary openscad install --latest`,
      `uv run apothecary slicer install`,
      `uv run apothecary firmware install --esp32`,
      `uv run apothecary firmware install --rust-esp32`.
- [ ] Run `uv run apothecary serve`, without `--simulated`, and open
      `http://127.0.0.1:6283/viewer`. The page lands on the garage.

## Prepared, nothing plugged in

Unplug every board. Nothing here opens a port, and nothing can move.

- [ ] Copy the state folder aside (`~/.apothecary`, without its `tools` folder).
- [ ] Run `uv run apothecary firmware devices`. It lists none of the machines' bridges.
      Open Pinned, in Site's tabs. Each pin reads `📌 site › node ← identity`. Take back
      any on a node it should not stand on. A pin's node says *not connected* in its
      Device section.
- [ ] **Plan the router.** Choose `cnc_router`, then ⚙ View › Machine view. Its Machine
      opens not connected, with its Cut card alone. Under *makes* choose `router_coupon`
      and press **Toolpath**. The file is kept, chosen and listed with its source. The
      preview slider draws its passes on the coupon where it stands on the table, and
      the coupon is seen through with the passes in it. ▶ Cut stays refused, and its title says ▶ Cut is the board's. Press **Keep
      as plan**. The card says the plan is kept.
- [ ] **Plan the printer.** Choose `printer_1`, open its Machine, choose a part under
      *makes* and press **Slice**. The preview draws the layers over the bed. With
      `bed_shims` under *makes*, the layers lie on the shims at the middle of the bed,
      and no second set of shims is drawn. Press **Keep as plan**.
- [ ] Close each Machine and open it again. The plan's part and file are chosen.
- [ ] Read both cards' file lists. The router's lists the printer's sliced file as
      *kept for a printer*, and ▶ Cut stays refused for it. The printer's lists the
      router's toolpath as *kept for a router*.

## Plugged in and pinned

- [ ] Plug the boards in and run `uv run apothecary firmware devices`. It lists the
      printer's board (FTDI, with a serial number), the ESP32's (CP2102) and the
      router's CH340 (no serial number), each on its own port. Note each port and the
      router's USB socket.
- [ ] **Pin the printer.** Choose `printer_1` in Site, choose its port in the Device
      section and press **Pin**. The pin goes to the printer's mainboard. With nothing
      printing, the status line says *asked it once what it is: Marlin …* (M115), and
      `printer_1` wears its ⚡ badge.
- [ ] Open `printer_1`'s Machine. Its plan's part and file are chosen.
- [ ] Unplug the printer's USB with its Machine open. The Machine opens as its plan. Its
      **Its board, not connected** card says *On USB* ✗, the port and USB socket the
      board was last on, and what to try. Plug it back in. The card scans once, and the
      board's Machine replaces the plan.
- [ ] **Pin the ESP32.** Choose `esp32_blink` and its port, then press **Query** and
      **Pin**. `esp32_blink` wears its ⚡ badge.

The ring opens with **Ctrl + right-click**, or `m` on the selection. An address below is
cells pressed in order on a numeric keypad. Inside a Machine, Ctrl + right-click opens
the device ring. From `printer_1`'s ring the same cells sit under Device, cell 7
(`⌗7…`).

## A port changes hands

Nothing here moves a machine.

- [ ] With the printer polled and armed, unplug it, plug the router into the same
      socket, then reload the page (the page's marks by board are
      [not built](plans/machine-identity-2026-11-07.md#not-built)). If the router takes
      the printer's port number, that port's Machine shows none of the printer's
      temperatures, job or log, and is not armed. The router's polls drive nothing onto
      `printer_1`.
- [ ] Look at the router's table in the world. Nothing of the printer's lies over it.
      Once the printer is back, its bed wears the newest reading kept for its board.
- [ ] Pin the router (section I), then plug the printer into the router's socket.
      `cnc_router` does not take the printer. Its node says *not connected*.
- [ ] Plug the pinned router into another socket and reload. `cnc_router` holds it on
      whatever port it took, and its pin is still `usb:1a86:7523`.

## A. The link, nothing armed

- [ ] Open the printer's Machine: click its ⚡ badge, or choose `printer_1`'s ring ›
      Device › Open (⌗78). Its state is `idle`, Status shows temperatures near the
      room's, and Temperature's chart fills after a few polls.
- [ ] Pull the filament out of the runout sensor. Within one poll the endstop chip reads
      `filament OUT`. Push it back. The chip reads `present`.
- [ ] Press **⏻ Reboot** twice, or choose Link › Reboot (⌗16). The boot banner lands in
      the log, the link is kept, and the next poll answers.

## B. Armed: heat

- [ ] Press **⚙ Control**. The pad pops out into a red window headed *printer_1 armed:
      it can heat and move*, counting down from 5:00. ⇥ Put back and ⧉ Pop out move the
      pad in and out of the Machine. The ring's Control › (⌗77) reads *Disarm*.
- [ ] Set the bed to **45**. The log shows `M140 S45`, and the target reads `/45°` on
      the next poll. Press **Off**. The target reads 0.
- [ ] Set the hotend to **150**. It climbs. Press **Off**.
- [ ] Set the fan to about 128. The part fan spins. Press **Off**.
- [ ] Set the hotend to **900**. It is refused before the port. The log says
      `above 300` and has no `M104 S900` line.
- [ ] Send nothing for five minutes. The latch lapses and the pad goes.

## C. Armed: motion

- [ ] Press **Home XY**, then **Home Z**. The probe touches at the bed's centre, and the
      position card reads X0 Y0 and a Z.
- [ ] Home each axis alone. At step **10**, press **X+**, **Y+** and **Z+** once each.
      Press **Home X**. Only X returns to 0, and the log says `G28 X`. Do **Home Y**,
      then **Home Z** last, with the nozzle clear of the bed. No bare `G28` is in the
      log. If Marlin refuses a Z home until X and Y are known, note its words.
- [ ] At step **10**, press **Y+**. The bed moves 10 mm, the nozzle marker in the world
      moves at the press, and the position card confirms within one poll. The ring's
      Control › Jog › Y+ (⌗728) does the same. Press **Y−** twice, then Motors › Off
      (⌗738).
- [ ] Run `uv run apothecary firmware printer <port> --query M503` before the corners.
      Keep its answer whole in a dated record: `M92`, `M301`, `M304`, `M851`, the
      `G29 W` points.
- [ ] Press the bed level card's **FL**, **FR**, **BL**, **BR**. The nozzle parks at
      each corner at paper height, and the card says which corners of the newest probe
      stand high or low against the mean. Turn each screw to a sheet of paper, then
      press **Home Z**.
- [ ] **Extrude**, from the Stream Deck's fourth knob (section J) or
      `POST /firmware/printers/command`. Load filament and heat the hotend to where
      Marlin extrudes. Marlin's own refusal below that is the only guard against a cold
      extrude. Send `M83` then `G1 E5 F200`. The extruder pushes 5 mm. `G1 E-5 F200`
      pulls it back. `G1 E11 F200` and `G1 E5 F400` are refused before the port
      (`extrusion beyond 10 mm`, `extrusion feedrate above 300`), as is `G1 E5` with no
      feed. Nothing is sent disarmed. After a print that left `M82`, the position
      card's E moves by 5, not to 5.

## D. Armed: levelling

- [ ] Press **▤ Probe bed**, or choose Control › Level › Probe (⌗748), and accept. The
      state card reads `leveling: homing`, then `probing`, and the temperatures keep
      updating. A jog meanwhile is refused (*a bed reading holds the port*). At `saved`,
      the heatmap redraws and the history has a *probe* row saying *probed X a–b, Y c–d
      mm* (the board's `G29 V3`). Compare its range with the last.
- [ ] In Runs (Panels › Machine › Bed), type the filament's bed temperature and a hold
      of 90 s, then press **▤ Probe hot**. The state card reads `heating`, `soaking`,
      then a probe twice. Runs gains two readings noted *heated 60 C, soaked 90 s,
      1 of 2* and *2 of 2*, and the bed's target reads 0 after.
      If the notes are missing, the board's `G29` said no `Bed X:` lines, and the
      reading's ⤓ log shows what it said.
- [ ] Press **Mesh on**, then **Read mesh** (⌗746). The record says *leveling on*.
      Apothecary never writes the printer's EEPROM.
- [ ] Set the bed to **60**. At the target, press **▤ Probe bed**. The range is under
      `measured.mesh_range_bound` in `parts/ender3/slicer.json`. Note the centre
      against the corners.
- [ ] Store the mesh from the printer's screen (Configuration › Store Settings),
      power-cycle the printer, then press **Read mesh**. The record is the probed mesh.
- [ ] After a probe, press **Home all**, then **Read mesh**. The record says leveling on
      or off. Off means a print with a mesh needs the stored-mesh start piece.
- [ ] Before naming `stored-mesh`, press **▤ Probe bed** once more, warm, after the
      store. The newest reading must be a probe under the bound.
- [ ] Look at the world. The relief over `printer_1`'s bed is the newest reading, and
      nothing of the printer's lies over the router's table.
- [ ] Find the nozzle's 0, 0 on the plate. Press **Home all**, jog to X0 Y0 Z5, and
      measure from the plate's front-left corner to the nozzle's tip, along X and Y.
      The frame model puts it 7.5 mm in from each edge of the 235 mm plate
      (`parts/ender3/slicer.json` `measured.bed_screws`, *not measured on printer_1*).
- [ ] Find each levelling screw. Press **Home all**, jog the nozzle over each screw's
      head, and press Fixes' **⌖ Here** with that screw chosen. `measured.bed_screws`
      holds the frame model's 7.5 and 212.5 until each is kept. Keep the plate's
      front-left and back-right corners the same way. Fixes draws the plate there, and a
      later slice prints within them (`printable_area`, *measured*).
- [ ] Print a first layer with the mesh on. Slice with the Print window's levelling
      *probe first* (or `bed_shims`), print, and cancel once the first layer is down.
      Its drawer's *made* row (Part › Feedback) says *levelling on*, the probe's
      offset, the mesh's range and where it probed.
      Then wipe the bed with isopropyl, and slice and print `first_layer_square`. Step
      the Print window's *first layer* row 0.05 mm at a time until the lines press flat
      into one sheet. Lines round and standing apart, or not holding, want a step
      lower. Lines thin, see-through or scraped want a step higher. File each square's
      look in its drawer. `M851` stays as the bench measured it.

Shims, once the bed's tilt is to be taken out at its mounts
([docs/bed-shims.md](../../../docs/bed-shims.md)):

- [ ] Heat the bed to the loaded filament's printing temperature, soak it about ten
      minutes, and press **▤ Probe bed** twice.
      `uv run apothecary bed runs --site garage --printer printer_1` lists both
      newest, each *heated*.
- [ ] Measure the bed screw and a mount's outer diameter with calipers, and keep them:
      `uv run apothecary bed mount --site garage --printer printer_1 --screw M3`
      (or `M4`, or `--hole` for another) `--outer` the diameter. `bed mount` alone
      then says both are kept and neither is a default.
- [ ] Run `uv run apothecary bed shims --site garage --printer printer_1`. It names the
      two readings, their floor, a shim or *none* for each corner, and the bow against
      `measured.mesh_range_bound`. Keep its output in the dated record.
- [ ] Slice the shims with the command it prints, print them in PETG or ASA, and fit
      each on the mount its label names, slot first, its tab out past the mount.
- [ ] Heat, soak and probe twice again. Run `uv run apothecary bed compare
      --site garage --printer printer_1` with `--before` each of the first pair
      and `--after` each of the second. The tilt is smaller, and each corner needs
      under a layer. `bed shims` with `--fitted` for each shim in place says whether a
      set should replace them.

## E. Print from here

- [ ] In *Print from here*, press **Choose File** and choose
      `examples/gcode/dry-run-square.gcode`. It lists as
      `dry-run-square.gcode · 23 lines`.
- [ ] Choose any `.gcode` with an `M500` line. It lists as *refused: line N: M500 saves
      settings to EEPROM*, and **▶ Print** stays refused for it.
- [ ] Press **▶ Print**, or choose Print › Send file (⌗794), and accept. The head homes
      and traces a 60 mm square 10 mm above the bed, with no heat and no extrusion. The
      card shows the line in flight, and the status line says the print started.
- [ ] Press **⏸ Pause** mid-square (⌗796). The head finishes what was queued and stops.
      Press **Resume** (⌗798).
- [ ] Press **⏏ Abort** twice. The log shows `M104 S0`, `M140 S0`, `M107`, `M84`. The
      history and Site's Jobs read *cancelled*, and the status line says the print
      ended.
- [ ] Print it again to the end. The job reads *done · 23/23*, the printer's screen
      says `dry run done`, and the state is back to `idle`.

## F. Slice, then print a real piece

- [ ] Choose a part under *makes* in *Print from here* (or a made piece's ring › Slice)
      and press **Slice**. The card shows OrcaSlicer's log, the kept G-code chosen,
      each setting with where it came from, and the estimate of time and filament.
- [ ] Read the G-code's start. `G28` comes before the first extrusion, and nothing is
      added to Z.
- [ ] Name `stored-mesh` after `home` in the profile's `start.modules` and slice again.
      `M420 S1` is on the line after the last `G28`. With the newest reading a read, or
      a probe over the bound, the slice is refused and says which.
- [ ] Load filament, press **▶ Print**, and watch the first layer. Note any stutter on
      long straight moves.
- [ ] Print `first_layer_square`. Keep the Print window's *first layer* row at what it
      shows (D). Leave the Z offset on the printer's screen alone, so `M851` stays the
      bench's.
- [ ] Hold the hotend at **200** for two minutes. The chart stays within ±2 °C. If not,
      tune the PID from the printer's menu.
- [ ] Extrude 100 mm of filament from the printer's screen and measure it. Set and
      store the e-steps there.
- [ ] Optional, with a camera over the bench: walk the loop of walkthrough page 03 on
      the real hardware. Camera › Add here, Device, Take picture, Find shapes, Make,
      Part › Edit, Slice, Print.

## G. Stop, and let go

- [ ] With the printer idle, press **⏹ E-STOP** (⌗71). It never asks. The log shows
      `Error:Printer halted. kill() called!`, and the next poll reads `offline`.
      **⏻ Reboot** brings it back.
- [ ] Armed, press **Home all**, then **⏹ E-STOP** while it homes. `M112` is in the log
      before the homing's answer. The axes stop at once if the firmware parses M112
      early (`EMERGENCY_PARSER`), else when the homing ends. Note which. **⏻ Reboot**
      brings it back.
- [ ] Press **Release**. The link drops, and the latch with it. `uv run apothecary
      firmware printer <the printer's port>` answers without a boot banner, and so
      does **⇄ Reconnect** in the Machine.

## H. The ESP32: the Rust blink, and the Arduino one beside it

- [ ] Open the **Bench** tab (or Panels › Tools › Bench › Bench, ⌗4388). Its toolchain
      card shows *Rust for the ESP32*, installed, with cargo's and espflash's versions
      (to install: Panels › Tools › Bench › Install › Rust ESP32, ⌗43866). Choose
      sketch **esp32_blink@rust-esp32 · esp32** and the ESP32's port, not the
      printer's.
- [ ] Press **Compile** (⌗4382). The log shows `cargo build --release --offline` and,
      last, *no build path in the image*. With the network unplugged it still builds.
- [ ] Press **Compile & upload** (Bench › Upload, ⌗4384) and accept. espflash ends
      *Flashing has completed!*, and the LED on GPIO 2 blinks once a second.
- [ ] Choose `esp32_blink`'s ring › Device › Open (⌗18). The Sketch card reads
      *should run esp32_blink@rust-esp32 · esp32*. Choose Device › Query (⌗14). The log
      says *heard esp32_blink say hello*, and the card says *✓ matches*.
- [ ] Press **Listen** (⌗114). The log shows `apothecary esp32_blink: hello`, the chip
      line, then `blink 1`, `blink 2`, … once a second, with the hello and chip line
      again every ten blinks. Note the chip line exactly.
- [ ] Flash **esp32_blink@arduino · esp32:esp32:esp32** the same way. Every line reads
      as the Rust build's. A difference is a defect of the Rust one.
- [ ] Press **Release**, then choose Device › Flash (⌗12). The Flashing card starts from
      the sketch the board should run.
- [ ] Start the server with `ARDUINO_CLI=none uv run apothecary serve`. The ESP32 is
      still found, its Machine says *found by rust-esp32*, and **Listen** still hears
      the hello. Opening the port should not reset the board. Note whether it did.
      **Probe** asks espflash for the chip and its MAC, and does reset it.

## I. The router: the AnoleX 4060-Evo Ultra 2

The controller answers `apothecary firmware printer <port>` at 115200 baud as
`Grbl 1.3a · Grbl_ESP32`, `Idle`. Its CH340 bridge (`0x1A86:0x7523`) has no USB serial
number, so its pin is kept under the bridge's make, `usb:1a86:7523`. The rest of this
section is not yet confirmed on the machine. [docs/cnc.md](../../../docs/cnc.md) says what is
assumed.

Stay at the machine while anything turns or moves, with a hand on its own red stop. The
page's ⏹ E-STOP is the controller's soft reset, and the button is faster. Turn the
spindle and move only with the table clear, and with no tool in the collet until the
last box.

- [ ] Run `uv run apothecary firmware devices` with the router's USB lead in. Note its
      port, the bridge's vid:pid and any serial number.
- [ ] Run `uv run apothecary firmware printer <port> --query '$I' --query '$$'`. It
      answers the firmware line (`Grbl 1.3a` by the maker's listing), the machine name,
      the build and the settings. Note any reset on opening the port (a banner in the
      log), the homing direction (`$23`), the travel (`$130` to `$132`) and the maximum
      feeds (`$110` to `$112`). The bounds in `apothecary/firmware/grbl.py` are held to
      what `$$` says here.
- [ ] Write the settings below from any GRBL terminal, never from here. Apothecary sends
      no `$` setting but the rotary's three, `$103`, `$113` and `$123`. Read each back with `--query '$$'`.
- [ ] Set `$13=0` and `$32=0`. Set `$10=3`, so a status report carries `Bf:` (or
      `$10=1`, and the host streams by `ok`).
- [ ] Check that `$130` to `$132` read 400, 600 and 130, and `$110` to `$112` against the
      feed cap. Where the travel reads otherwise, open `cnc_router`'s Machine: the status
      line says the controller's travel and the site's, the wire box is drawn at the
      controller's, and Selected says so under the working area. Measure the table and
      the base, set them in `cnc_router`'s numbers and press **⇩ Keep here**
      ([docs/cnc.md](../../../docs/cnc.md#the-machines-size-and-changing-it)). The router is drawn as
      it is built from then on. Set `$30=24000` and `$31=0`. Leave `$120` to `$122` and `$24` to `$27`,
      and note them.
- [ ] Jog 100 mm in X and measure it with a rule or a dial indicator. Check `$100` to
      `$102` against the 4 mm lead.
- [ ] Press **Home**. Note the corner and the machine position after the pull-off. Then
      set `$20=1`.
- [ ] Check that `$21` reads 1, as the controller keeps it, then run the spindle at full
      speed for a minute with no tool. No `ALARM:1` appears. If one does, set `$21=0`.
- [ ] Touch the probe plate by hand. The pins show `Pn:P`. Press **Probe Z** at the four
      corners and the centre, and keep each `[PRB:…]`. More than 0.2 mm between them is
      the Z plate to tram.
- [ ] Surface the spoilboard from a CAM post's file. Keep the dial's position and the
      bit's feed and depth with the cut.
- [ ] **Pin the router.** Choose `cnc_router` in Site and its port in the Device
      section, and press **Pin**. The status line says it was asked `$I`, and
      `cnc_router` wears 🪚. Pinned lists
      `garage › cnc_router.frame_system.controller ← usb:1a86:7523`.
      `GET /firmware/pins` gives the pin `"kind": "router"`.
- [ ] Open `cnc_router`'s Machine. Its plan's part and file are chosen, and ▶ Cut is
      offered.
- [ ] Read the Machine. It reads `idle` beside the controller's word (`Idle`, or `Alarm`
      with homing required on power-up), with the work and machine positions, the
      spindle off and no pins on. Press each limit switch by hand. Its pin shows within
      one poll and goes on release.
- [ ] **Prove a home first.** With no switch yet pressed, press **Home Z**. It is
      refused, and the status line says which way Z will seek, how fast and how far,
      that its switch has not been seen and that it has not been jogged that way. Jog Z
      1 mm that way. The tool rises. Hold Z's switch by hand for two seconds. The pins
      show `Z`, and with `$21=1` the controller is in alarm (`ALARM:1`). **Home Z** now
      goes. Do the same for X and Y.
- [ ] Press **⚙ Control**. The pad is headed *cnc_router armed: it can turn and move*.
      Press **Home** (`$H`). The gantry seeks its switches, the state card reads
      `running (Home)` then `idle`, and the machine position reads the pull-off near
      zero. Note which corner is home.
- [ ] Home each axis alone, with the tool well clear of the work and a hand on the red
      stop. At step **10**, press **X−**, **Y−**, **Z−** once each, then **Home Z**,
      **Home X** and **Home Y** in that order. They send `$HZ`, `$HX`, `$HY`, never a
      bare `$H`. The state card reads `running (Home)` then `idle`, only that axis goes
      to its switch and pulls off, and the other two readings are unchanged. An `error:`
      or `ALARM:` in the log means this Grbl_ESP32 build takes no single-axis home. Note
      its number, and `$H` stays the way to home.
- [ ] At step **10**, press **X−**, **Y−**, **Z−** once each. The tool moves 10 mm, the
      work position follows within one poll, and the marker in the world moves the same
      way. The controller refuses a jog past the travel (`error:15`), and the log says
      so.
- [ ] Press **Spindle On** at 8000 with no tool. The router turns and the card reads the
      speed. Press **Off**. Set 30000. It is refused before the port.
- [ ] Press **XYZ zero here**, jog away and press **Go to zero**. The tool returns.
      Press **Z zero here** with the plate under the collet, then **Probe Z** 25 mm.
      The touch is in the log (`[PRB:…:1]`), and `$#` says where.
- [ ] **The plate's thickness.** Measure the touch plate with calipers and type it in
      **plate**. It is there after a reload. Clip the lead to the bit and touch the
      clip to the plate by hand. **Pins on** shows *probe*. Put the plate on the stock
      under the bit and press **Probe Z to plate**. The bit touches and lifts 5 mm. The
      work Z reads the thickness plus 5, and `$#` has it in G54 with G92 at zero. Press
      E-STOP, then Unlock. The work Z is still there. Take the clip off and press
      **Probe Z to plate** from 60 mm up with a depth of 10. It touches nothing, says
      so and sets nothing, and the controller is in alarm.
- [ ] Press **▦ Probe table** in the Table map card, with the probe's lead closing at
      every grid point (clipped to the table, or the plate under the whole grid). After
      the card's question, the spindle goes off, the router homes and touches nine
      points, counted on the card. The map is kept, listed in the card's history and
      laid over the table in the world. Note the time per point and that each probe
      reaches the table. More than 0.2 mm across the map is the Z plate to tram.
- [ ] Press **⏸ Hold** mid-jog of 50 mm. The gantry stops, and the state reads
      `hold (Hold:0)`. Press **▶ Resume**. The gantry finishes the move.
- [ ] Press **⏹ E-STOP** while jogging. The banner is in the log, the log says `RESET`
      went, and the state is `alarm` with `3` (reset while in motion). **Unlock** (`$X`)
      or **Home** brings it back.
- [ ] In *Cut from here*, choose `examples/gcode/dry-run-square.nc` (a square 10 mm
      above the table, the spindle off). It is kept for a router and listed with its
      line count. A file with a `$` line or `M6` lists as refused, and ▶ Cut stays
      refused. Choose the printer's `examples/gcode/dry-run-square.gcode` here. It
      lists as refused, and the log names each refusal: `M117`, `M84` and every
      `G4 P500` (500 s to GRBL).
- [ ] Run the plan's toolpath with no tool and the spindle off, 10 mm above the stock.
      Jog the tool over the stock's front-left corner, 10 mm high, and press
      **XYZ zero here**. The preview draws the passes from that zero. Each operation is
      named on the progress line.
- [ ] Press **▶ Cut** and accept. The tool traces the square. **Pause** holds it
      mid-side, and **Resume** goes on. Press **Cancel** twice. A hold, the reset and
      the spindle off follow, and the job reads *cancelled* in Site's Jobs. Cut again
      to the end. The job reads *done*.
- [ ] Make the first real cut, with a tool and stock, from a CAM post's file, the
      spindle at its dial's speed. Watch the first pass.
- [ ] **The 😮.** Under *makes* choose `router_emoji`, press **Toolpath**, and cut it
      from 6 mm stock with the 6 mm end mill. Its drawer opens in Part › Feedback at
      the cut's end. Measure an eye, the mouth and the face across with calipers, type
      them under **measured** in that order, and press **Keep**. The status line says
      each size's error, and the scale and tool's allowance kept for `cnc_router`.
      Press **Toolpath** again. `tool_allowance` shows that value, *measured*. Note the
      scale. Past a few tenths of a percent, check the steps per millimetre (`$100`,
      `$101`), which nothing here changes. The tour's *Calibrate a router* is the same
      by stages.
- [ ] **The spacing between tiles, on the table.** Set **tiles** to 2 by 2 with the 😮
      under makes, **Toolpath**, and cut it from stock 164 mm square. Measure **across**
      from an edge of tile a's eye to the same edge of tile b's, and **up** to tile c's:
      84 mm each as designed. Type them first under **measured**, then tile a's eye,
      mouth and face. The status line says how far X and Y moved and the setting that
      would correct each. Nothing is sent.
- [ ] **The spacing round the rotary.** With the rotary and the 1 mm end mill fitted, the
      tour's *Calibrate a router*, stage 7, names the 12 mm badge tiled 4 by 3. Choose
      **wrapped**, **Toolpath**, and cut it. Measure **across** along the bar, **round**
      straight across with calipers between tile a and the tile a row round from it, and
      the **stock** across. The status line says how far A turned, with its `$103`.

### The rotary axis

Nothing of the rotary has been tried on the machine. Its figures are the kit's manual's
(`parts/anolex_rotary_module/manual.json`), and everything here ran on the simulated router.
[docs/cnc.md](../../../docs/cnc.md#the-rotary-axis) says what is assumed. The rotary turns without end and
has no switch: keep fingers, sleeves and leads clear of the chuck whenever control is armed.

- [ ] With the power off, bolt the rotary across the table, its axis along X, and plug its
      cable into **A-Motor**. Measure where its chuck's jaws and its axis stand in work
      coordinates, and the stock it holds. Note any figure on the manual's Dimension page
      that differs (base 410 × 125 mm, axis 60 mm over the table).
- [ ] Power on and read `$$` from a terminal: note `$103`, `$113`, `$123` and `$133` before
      anything is written. Note whether `MPos` has four numbers with the rotary plugged in, as
      it had without (`MPos:168.074,-127.100,-68.765,0.000`).
- [ ] **Upgrade a machine**, on `cnc_router`. At Numbers, tick `with_rotary`, type
      `rotary_x`, `rotary_y`, `rotary_stock` and `rotary_stock_length`, and **⇩ Keep here**.
      The rotary is drawn on the table where it stands, and rides Y with it.
- [ ] At **Axis**, arm the Machine. The pad has **Rotary**, saying the controller is not
      set for it. Press **Set for the rotary**. The log shows `$103=444.444`,
      `$113=3000.000`, `$123=200.000` and `$$`, and the line says *the controller is set for
      it*. Read `$$` from a terminal: the three are kept after a power cycle.
- [ ] Choose **+90** and press **Turn A**. Put a mark on the chuck first: it turns a
      quarter, and the Machine says `A90.0°`. Turn **−90** back. Turn **+90** four times:
      the mark is where it began, to the eye. Note which way +A turns, seen from the
      tailstock.
- [ ] Turn **Turn A** with the rotary **not** fitted (untick `with_rotary` and keep): it is
      refused before the port, saying so. Tick it again.
- [ ] On the deck's Jog screen, knob 4 turns A, 10° a step at step 1 mm. On Cut it turns
      nothing. With `with_rotary` unticked and kept, its panel is greyed, says *no rotary
      fitted*, and a turn sends nothing.
- [ ] Clamp a 30 mm round bar and bring the tailstock up. Jog the bit's tip onto the
      tailstock centre's point and press **XYZ zero here** and **A zero here**. Then jog X
      to where the bar begins and zero X alone with `G10 L20 P1 X0` from a terminal: the
      pad has no X zero of its own. Note whether it should.
- [ ] With no tool and the spindle off, choose `rotary_coupon` under makes and press
      **Toolpath**. Run it 10 mm above the bar (zero Z 10 mm high). The tool lifts to Z 20
      before every turn and never turns A lower.
- [ ] Cut the rotary coupon in wood with a 6 mm end mill. Measure across each pair of
      opposite flats with calipers (22 mm designed) and the angle between neighbouring
      flats with a square. Note both. More than 22 says Z's zero stood above the axis; the
      pairs unequal say Y's stood off it; flats not square say `$103`.
- [ ] Engrave `rotary_text` with a 1.5 mm end mill fitted (Tool), 0.8 mm deep. The word
      reads along the bar, its letters standing round it.

## J. The Stream Deck +

Plug the deck in and close Elgato's own software, which holds the device. Nothing here
moves a machine until the knobs.

- [ ] Run `uv sync --extra deck`, then `sudo apt install libhidapi-libusb0` (Debian and
      Ubuntu). `uv run apothecary check` lists *Stream Deck +* with both tools found.
      The Bench's card says the same, and its Install is greyed.
- [ ] Run `uv run apothecary firmware decks`. It lists the deck as `0x0fd9:0x0084`,
      8 keys, 4 knobs, and opens nothing. Without the device's udev rule, a command
      that acts on it says it cannot be opened.
- [ ] Send `PUT /firmware/decks/{id}/keys/0` with `{"text": "X+", "colour": "blue"}`,
      with the id the list gave. Key 0, top left, shows *X+* on blue. The strip takes
      `PUT .../strip`. `GET .../keys/0/image` is the picture sent.
- [ ] Press each key, turn each knob a click each way, press each knob, and tap, hold
      and drag the strip. `GET .../events` lists each: a key's press and
      release, a knob's steps (clockwise positive), the press, and the touch's
      kind and strip coordinates (the strip is 800 wide, 100 tall).
- [ ] Send `POST .../release`, then draw a key again. The deck is opened afresh.

Then the knobs. Pin the printer as in *Plugged in and pinned* and the router as in section I, with the bed
clear and the tool clear of stock. Start the layout with
`POST /firmware/decks/{id}/control` `{"on": true}` (or `APOTHECARY_DECK_CONTROL=1`).
Keep a hand on each machine's own power switch, which is faster than the deck's stop
keys.

- [ ] Read the layout. Top row: **PRINTER** (the hotend's temperature over the bed's),
      **ROUTER** (its state over the spindle), **STEP**, **DISARM** (grey, *nothing
      armed*). Bottom row: **STOP** (printer_1), **STOP** (cnc_router), a dark key, a
      bright red **STOP ALL**. The strip names six screens with *Jog* lit, the printer's
      X, Y and Z over knobs 1 to 3, and *printer_1 · disarmed*. Press **ROUTER**. Its
      key is framed in white and the strip says *cnc_router*. Every word reads from
      where a person stands at the bench.
- [ ] Disarmed, turn every knob. Nothing moves, the strip says *disarmed*, and the
      control latch is still disarmed.
- [ ] Arm from the deck. Hold **ROUTER** for a second. The strip says to long press
      again within 5 s, and control stays disarmed. Wait 6 s and hold again. It stays
      disarmed. Hold twice within 5 s. The strip says *armed* with the minutes left, and
      the Machine's pad pops out red. A short press, **STEP** or a knob between the
      holds breaks the pair. The second hold counts from its start, so a three-second
      hold still arms.
- [ ] Armed, read **DISARM**. It is red and says *every machine*. Press it. The strip
      says *disarmed*, the key goes grey, the Machine's pad goes back, and a knob moves
      nothing. It stops nothing: pressed during a jog of 50 mm, the jog finishes.
- [ ] Arm the router, from the deck or ⚙ Control. Set **STEP** to 1 mm and turn knob 1
      one click clockwise. X moves 1 mm toward +X, and the strip shows the new position
      within a poll. Counter-clockwise moves it back. Knobs 2 and 3 do the same on Y
      and Z. At 10 mm, a fast turn of 70 clicks is refused (`move beyond 600`) and
      nothing moves.
- [ ] Start the spindle at 8000 from the Machine, with no tool, and turn knob 4. The
      spindle keeps its speed: knob 4 is the rotary's (The rotary axis, above).
- [ ] Press the router's **STOP** during a jog of 50 mm, control disarmed. The soft
      reset goes, the banner is in the log, the spindle is off, and the printer is
      untouched. Then use the machine's own switch. Note in a dated record which
      stopped the gantry sooner.
- [ ] Press **STOP ALL** with the spindle turning and the hotend heating. The printer
      halts (`M112`) and the router resets, each in its own log, and the strip names
      both. Unplug one machine's USB and press it again. The other still stops, and the
      strip names the one it could not reach.
- [ ] Choose **PRINTER** and arm it, with the bed clear. Knobs 1 to 3 jog X, Y and Z in
      the chosen step. Each jog is `G91`, `G1 .. F3000`, `G90` in the board's log.
      Disarmed again, the same turn sends nothing.
- [ ] Turn knob 4 on the printer, with filament loaded and the hotend where Marlin
      extrudes. One click clockwise pushes 1 mm (`M83`, `G1 E1 F200`), and
      counter-clockwise pulls it back. Below Marlin's minimum, the board refuses and the
      log says so. The printer's **STOP** halts it (`M112`), as does the page's E-STOP.
- [ ] Tap each name on the strip: **Bench**, **Jog**, **Home**, **Print**, **Temps**,
      **Bed**. Each shows its screen and lights its name, and a tap near the line
      between two shows the one under the finger. Press each knob. The next screen
      shows, and Bench after Bed. The events list a `short` touch with its `x` per tap,
      and a knob's press and release.
- [ ] Swipe the strip from right to left, then back. The screens go one along a swipe
      and stop at either end. The events list `drag` with `x` above `x_out` (a finger
      moving left), one report for the whole stroke.
- [ ] Armed, on any screen but Jog, turn every knob. Nothing moves, and the strip says
      the knobs move nothing there, knob 4 as the others.
- [ ] Poll the printer from its Machine for a few minutes while it heats. **Temps**
      draws the hotend and the bed rising toward their dashed targets, and
      **PRINTER**'s key shows a spark line of the same. Close the Machine. The graph
      stops at the last poll, and the footer says how long ago it was read.
- [ ] Choose **Home**, with the printer armed and the bed clear. A short press of
      **HOME** says to hold it, and nothing moves. Held a second and let go, the printer
      homes (`G28` in its log) and the strip says *printer_1 homed*. Disarmed, the same
      hold is refused. On the router, **HOME** is refused until its homing is proved.
- [ ] Choose **Bed**, with the printer armed. Hold **PROBE** a second. The bed's reading
      begins. The strip says its stage, then the mesh's colours, its range and that it
      was probed just now.
- [ ] Start a print. The deck brings **Print** forward once, with the file's name, a
      bar and the stage, and **PRINTER**'s key shows its bar. Tap **Jog**. The knobs
      say the print holds the port, and a turn of knob 1 moves nothing. **Bench** shows
      both machines and the print's bar. Cancel the print. Print says *cancelled* until
      the strip is touched there.

## K. The footpedal

The pedal is an Arduino Uno (or a Nano, with `--fqbn
arduino:avr:nano:cpu=atmega328old` for a CH340 clone) wired as
[parts/footpedal/footpedal.ino](../../../parts/footpedal/footpedal.ino) says: six
buttons, on pins 2, 3, 4, 5, 8 and 7, and the LED strip's data on pin 6. Its
serial line carries MIDI for Hairless MIDI, so it says no hello and Query does
not find it.

- [ ] Run `uv run apothecary firmware install --avr`, then `uv run apothecary
      firmware libraries --install FastLED@3.10.5 --install "Control
      Surface@2.1.2"`, the versions its `firmware.json` pins.
- [ ] In the **Bench** tab, choose sketch **footpedal@arduino · arduino:avr:uno** and
      the pedal's port, not the printer's. **Compile** (⌗4382) ends with the sketch's
      size. **Compile & upload** (⌗4384) ends without an error.
- [ ] Release the port, and open it in Hairless MIDI at 115200 baud, its MIDI out to a
      monitor. Press and release each button. Each sends a Note On and a Note Off on
      channel 1, notes 1 to 6 in the pins' order above (C#-2 to F#-2 where C-2 is
      note 0).
- [ ] Send notes 1 to 8 to the pedal from Hairless's MIDI in. Each lights one LED of the
      strip, and its Note Off puts it out.

## L. joe listens to printer_1

joe hears printer_1 through its own microphone while a job runs, tells the hub what it
heard of each stage, and drives nothing (joe's own `docs/paths/workshop.md`). Settings
are made in joe's **Workshop** window and the Family view's **Members** window. The
sound is measured and never kept.

The hub's table starts joe from the clone that has the listener, with
`JOE_ALLOW_FAMILY`, `JOE_ALLOW_WORKSHOP` and `JOE_ALLOW_MICROPHONE`, each `"1"`, in the
entry's `environment` ([docs/family.md](../../../docs/family.md#members-it-starts)). joe's page is
`joe serve`'s, on a port of its own.

- [ ] Plug the microphone in at printer_1, apart from the camera, which has its own.
      joe's **Workshop** › **Microphone** lists it by name. Choose it and press
      **Test**. It reads a level. Tap the printer's frame during a second **Test**. It
      reads a louder peak. The camera's input is not chosen.
- [ ] In **Workshop** › **Machine**, choose printer_1's node,
      `printer_1.frame_system.mainboard`, not *Every machine on the hub*. Tick **Listen
      whenever joe starts**.
- [ ] Open ⊞ Windows › joe. joe *answers*, is *started by the hub*, and *holds no
      token*. Press **Hand joe a token**. The window says *joe keeps its new token*,
      **Members** says joe *holds a token*, and **Workshop** says a token is kept. The
      window shows the microphone and machine chosen in **Workshop**.
- [ ] Press **Start listening** with nothing running. It says *No job is running on
      printer_1.frame_system.mainboard.*
- [ ] Run E's dry-run square. **Workshop** names the job and its stage, `homing` then
      `printing`, and each window's measures. Its first line, G90, is `printing` for an
      instant before the homing. The last observation is *accepted by the hub (201)*.
- [ ] Run F's real slice to the end. joe hears the hub's stages in order, after the
      job's own `starting`: `homing`, `heating` (the bed), `probing`, `heating` (the
      nozzle), `first layer`, `printing`, `done`. No `printing` comes before the first
      layer. Note in Results each stage's level range, dominant frequency and onsets,
      from the stage summaries.
- [ ] After it ends, open Part › Feedback › the piece's drawer › **heard**. It lists
      joe's first window, each change it told, each stage's summary and the job's.
- [ ] Start a voice conversation on joe's page during a print. **Workshop** says it is
      *yielding the microphone*, and listens again when the conversation ends.
- [ ] Unplug the microphone during a print. **Workshop** says *the microphone chosen
      ... is not among this machine's inputs now*, and no other input is opened (the
      camera's included). Plugged back in, it listens again within a window.
- [ ] Look in joe's `Data/`. It holds `workshop.json` and `workshop-token`, and no
      recording of the workshop.

## Results

| Section | Date | Passed | Notes |
|---|---|---|---|
| Setting up | | | |
| Prepared, nothing plugged in | | | |
| Plugged in and pinned | | | |
| A port changes hands | | | |
| A. The link | | | |
| B. Heat | | | |
| C. Motion | | | |
| D. Levelling | | | |
| E. Print from here | | | |
| F. Slice and print | | | |
| G. Stop and let go | | | |
| H. The ESP32 | | | |
| I. The router | | | |
| J. The Stream Deck + | | | |
| K. The footpedal | | | |
| L. joe listens to printer_1 | | | |
