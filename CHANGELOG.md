# Changelog

## [0.22.1] — 2026-12-10

### Fixed
- **obexd crashed at every reboot, leaving `obex.service` failed.**
  Bluetooth stopped while the daemon still held its message, contacts
  and cover-art sessions open, and obexd aborted when the iPhone's link
  dropped under them. The daemon now holds a shutdown delay lock from
  logind and closes those sessions when a shutdown starts, before
  Bluetooth stops.

## [0.22.0] — 2026-10-30

### Changed
- **Per-app notifications come back without disconnecting the iPhone.**
  When the iPhone is connected over classic Bluetooth only, the daemon
  no longer disconnects it and reconnects it over LE. It has the
  computer connect the iPhone over LE as well, the next time the iPhone
  advertises over LE, so messages, calls and media carry on. While the
  iPhone stays on classic Bluetooth only, the daemon repeats this every
  10 minutes. `iphonebridge ancs-enable` does the same at once, without
  a disconnect, and waits up to a minute for the LE link.

### Fixed
- **Per-app notifications could stay off for good.** Once BlueZ had
  dropped the iPhone from the computer's list of LE devices to connect
  automatically, the computer could not recognise the iPhone's rotating
  LE address, so every LE reconnect by the daemon and by `ancs-enable`
  failed with `le-connection-abort-by-local`. Both now put the iPhone
  back on that list.
- **`iphonebridge ancs-enable` reported "ANCS service visible" while the
  iPhone was connected over classic Bluetooth only.** It now reports
  success only when the LE link is up and the iPhone's ANCS service is
  present, and otherwise says which of the two is missing.

### Known
- **After a reboot, per-app notifications can take until the iPhone is
  next unlocked to come back.** The computer can only connect the
  iPhone over LE while the iPhone advertises over LE, which it does
  while awake.

## [0.21.1] — 2026-10-28

### Fixed
- **The iPhone disconnected and reconnected every 10 minutes when it
  would not take the LE link back.** To bring per-app notifications back,
  the daemon disconnects the iPhone and reconnects it over LE. When iOS
  refused LE, or connected it without per-app notifications, the daemon
  tried again every 10 minutes all night, and each try interrupted
  messages, calls and media. The wait now doubles after each try that
  brings no per-app notifications, from 10 minutes up to 4 hours, and
  starts over once they work.

## [0.21.0] — 2026-10-28

### Changed
- **Per-app notifications come back by themselves after a reboot.**
  After a reboot or a Bluetooth restart the iPhone reconnects over
  classic Bluetooth only, and notifications need an LE link, so they
  stopped until `iphonebridge ancs-enable` was run again. The daemon now
  notices within a minute and does what `ancs-enable` does: it
  disconnects the iPhone, reconnects it over LE, then reconnects calls
  and media controls. It never does this during a call, and tries again
  every 10 minutes if the phone refuses LE.

### Fixed
- **Desktop popups never appeared when the daemon started before the
  desktop's notification server**, as it can at login, and stopped for
  good when the notification server restarted. The daemon now finds the
  notification server whenever it shows a popup.
- **The app's Status tab and `iphonebridge doctor` said per-app
  notifications were working while the iPhone was connected over classic
  Bluetooth only.** Both now check the LE link itself.
- The `ancs-enable` entry in `iphonebridge(1)` said it needs
  `Experimental = true` in `/etc/bluetooth/main.conf`; it needs
  bluetoothd running with `-E --noplugin=hfp`, as the README says.

### Known
- **Messages, calls and media pause while the daemon reconnects the
  iPhone over LE.** The pause happens once after each reboot or Bluetooth
  restart. BlueZ cannot add the LE link while the classic link is up,
  so the daemon has to disconnect the phone first.
- The automatic reconnect needs bluetoothd running with `-E`, the same
  systemd drop-in `ancs-enable` needs.

## [0.20.5] — 2026-10-27

### Fixed
- **Calls stayed unavailable after oFono restarted or crashed, until the
  daemon was restarted.** The daemon looked for oFono only when it
  started, and gave up when oFono wasn't running then. It now follows
  oFono's D-Bus name: it picks oFono up whenever oFono starts, and drops
  the iPhone's modem, ending any tracked calls, when oFono goes away.
- The README's calls troubleshooting gives a systemd drop-in that
  restarts oFono after a crash, which Ubuntu's `ofono.service` doesn't do.

## [0.20.4] — 2026-10-27

### Added
- **The daemon's `GetStatus` reports calls and media control.** Its JSON
  answer gains `hfp` (oFono's call control for the iPhone is ready) and
  `avrcp` (the iPhone's media player is connected), next to `map`,
  `pbap` and `ancs`, so a setup script can wait until every feature
  works.

### Changed
- **Messages and contacts come up sooner after the toggles are turned
  on.** While the iPhone refuses them, the daemon retries every 10
  seconds for the first 5 minutes, then every 60 seconds as before.
  After a fresh pairing, iOS accepted them 3 minutes 10 seconds after
  the daemon started, and the 60-second retry added up to a minute on
  top.

## [0.20.3] — 2026-10-27

### Fixed
- **Calls failed after following the per-app notifications setup on
  BlueZ 5.86 and later.** The setup said to set `Experimental = true`
  in `/etc/bluetooth/main.conf`, which also turns on BlueZ's own
  Hands-Free client (the plugin `hfp`); that client connects to the
  iPhone by itself and takes the Hands-Free link oFono needs, so the
  HFP modem timed out powering on. The setup, and the advice
  `ancs-enable` prints, now use a systemd drop-in that runs bluetoothd
  with `-E --noplugin=hfp`. The calls troubleshooting also covers
  reconnecting calls and media controls after `ancs-enable`.
- **The deb install steps said to start the pairing from the
  computer**, which gave a bond without the Low Energy keys per-app
  notifications need on an Intel BE200 adapter. They now start it on the
  iPhone, as the README and DEVELOPMENT.md already did.

## [0.20.2] — 2026-10-27

### Changed
- **The app is named iPhone.** The app launcher, the window title, the
  app name on desktop notifications and the software-centre listing all
  say iPhone. They said iphonebridge, except the window title, which said
  iPhone Bridge.

## [0.20.1] — 2026-10-27

### Fixed
- **Per-app notifications, media controls and the phone's battery level
  never reached an iPhone that BlueZ first saw over Bluetooth LE.** BlueZ
  names a device's D-Bus object after the address it first saw, and an
  iPhone advertising over LE uses a random one. After pairing, BlueZ
  reports the iPhone's public address but keeps the random path, while
  the daemon built the path from the public address and watched an
  object that didn't exist. `doctor` reported "iPhone not found on the
  adapter" and `ancs-enable` reported the iPhone not found. The daemon,
  `doctor` and `ancs-enable` now find the iPhone's object by its
  address. A pairing the iPhone starts, which the install steps now ask
  for, is likely to produce such a path.

## [0.20.0] — 2026-10-27

### Changed
- **The daemon runs confined by an AppArmor profile.** It now runs as
  `/usr/libexec/iphonebridge/iphonebridge-daemon`, and the package
  installs a profile in enforce mode, `/etc/apparmor.d/iphonebridge`,
  that attaches to that path. The `iphonebridge` command stays
  unconfined.
- **No sudo, no group, no reboot.** The daemon no longer runs
  `sudo btmgmt`. When the adapter's class is wrong, it starts the
  system unit `iphonebridge-cod.service`, which a polkit rule lets a
  local user start, and nothing else. The package no longer creates the
  `iphonebridge` group or installs the two sudoers rules, and an
  upgrade removes all three. Installing is now `apt install` followed
  by `systemctl --user start iphonebridge`.
- **The daemon restarts obexd over D-Bus** instead of running
  `systemctl --user restart obex`.
- **Pair from the iPhone.** The install steps now start the pairing on
  the iPhone. On an Intel BE200 adapter, a pairing the computer started
  stored classic Bluetooth keys only, which per-app notifications
  cannot use.
- `ancs-enable` names both reasons BlueZ can hide the PreferredBearer
  control: experimental interfaces off, or a bond with no Low Energy
  keys. It used to name only the first.

### Fixed
- **No cover art while BlueZ's `mpris-proxy` runs.** The iPhone opens
  one image channel per computer, and `mpris-proxy`, a user service
  the bluez package enables, usually opens it first. The daemon
  now copies the cover `mpris-proxy` downloads when the iPhone refuses
  it the channel.

## [0.19.0] — 2026-10-09

### Added
- **Clear all** at the foot of the Notifications tab dismisses every
  card at once: each one leaves history and the feed, and the ones
  still current on the phone are dismissed there too, exactly as a
  single ✕ does. No confirmation, as in Notification Center.

### Fixed
- **The ✕ on a notification card could not be clicked on KDE.** The
  desktop style draws the list's scrollbar as a 14 px track over the
  cards' right edge, where the ✕ sits, so a click meant for the ✕
  landed on the track and paged the list. The scrollbar now sits in
  the gutter beside the cards.
- **The Notifications tab filled with copies of every notification.**
  Each time the phone's BLE link dropped and came back, the daemon
  subscribed to the ANCS characteristics again without letting go of
  the previous subscription. With N subscriptions stacked, every
  notification was delivered N times, its details requested N times,
  and each of the N replies handled N times: N² copies per
  notification, logged and shown. The daemon now drops the old
  subscription when the characteristics go away and before every new
  one, and on startup it compacts copies an earlier version already
  logged, keeping the first of each.
- **A notification the phone re-sent unchanged became a second row.**
  iOS re-announces a notification under the same uid when its app
  touches it. The daemon now ignores a re-send whose app, title and
  body match what it already delivered for that uid in the current
  BLE session.

### Known
- The startup compaction keeps copies of one notification logged more
  than a minute apart, since a later Bluetooth connection can reuse a
  uid for something new. A log written by an earlier version may keep
  a few such repeats; dismiss them by hand or with Clear all.

## [0.18.2] — 2026-09-11

### Fixed
- **`doctor` reported per-app notifications available while the app's
  Status tab said Not detected.** BlueZ keeps the ANCS service UUID from
  the phone's last LE session, so doctor read the grant as live while the
  phone was reconnected over classic Bluetooth only, with nothing to carry
  ANCS. Doctor now also requires the ANCS characteristics to exist under
  the phone right now, the same condition the daemon waits for, and names
  the state it finds: not paired, no ANCS on the bond, disconnected,
  connected over classic Bluetooth only (run `iphonebridge ancs-enable`),
  or live.

### Changed
- The documentation described the ANCS grant as an allow-notifications
  prompt that had replaced the third Bluetooth toggle. iOS now offers it
  as a third toggle again, **Share System Notifications**; the docs,
  `ancs-enable` and doctor describe both, and the README covers the case
  of that toggle being on while the Status tab reads Not detected.

### Known
- The Status tab still labels the row **Show System Notifications**,
  where the phone's toggle now reads **Share System Notifications**.

## [0.18.1] — 2026-09-01

### Fixed
- **Messages from different shortcodes shared one conversation.** Texts
  from a five- or six-digit sender — transit alerts, bank alerts,
  verification codes — were not merged by resemblance: they were given
  no identity at all. The number was shorter than the seven-digit floor
  that keeps a label like "Mom" from being read as a phone number, so
  every shortcode in the log fell back to the same placeholder thread
  and unrelated services read as one conversation. A short, purely
  numeric sender is now identified by its own digits, and how it is
  punctuated ("242-73" and "24273") no longer splits it. Existing
  conversations come apart on their own the next time the app starts;
  nothing is migrated.

## [0.18.0] — 2026-08-28

### Added
- **The emoji picker names the emoji under the cursor**, in a strip along
  its bottom edge. Two cells can hold the same picture and still be
  different emoji: Norway, Bouvet Island and Svalbard fly one flag
  between them, and the name is the only thing that separates them.

### Fixed
- **The emoji picker showed the same emoji more than once.** The system
  dictionary lists a sequence once for every arrangement of the
  invisible selector that asks for its emoji form, and the picker drew
  every one of them — 397 of its cells repeated a picture already on
  screen, 175 in People & Body alone. Each emoji now appears once.
- **The Status page cut off its "Check again" button** at the window's
  default size. The window opens taller.

### Changed
- **The Music tab is now Now Playing.** It addresses whichever player the
  iPhone has in front rather than a named app, so it has always driven
  podcasts and audiobooks exactly as it drives music. The name says so
  now, and the empty state names them.
- The message field's text is closer in size to the messages it sends.

### Known
- Some flags still appear more than once, because different countries fly
  the same design: Norway, Bouvet Island and Svalbard, or France,
  Clipperton Island and St. Martin. Hovering names them.

## [0.17.0] — 2026-08-28

### Added
- **Skin tones in the emoji picker.** The button beside the search field
  opens the six choices, neutral and the five tones; the one you pick
  applies to every emoji that has variants, follows into what you send,
  and is remembered between sessions. The toned forms are read from the
  system dictionary rather than assembled, so joined sequences (a
  bearded man, a person with a hair colour) come out as one glyph
  instead of two.
- **[`AUDIO.md`](AUDIO.md)**, on when to listen over Bluetooth with this
  app and when a player running on the computer sounds better, with the
  reasons: Bluetooth encodes the audio a second time, and no Bluetooth
  codec carries Apple Music Lossless.

### Fixed
- The picker's no-data message named only one of the two packages it
  needs, sending anyone missing the other to the wrong place.

## [0.16.0] — 2026-08-28

### Added
- **Emoji picker in the composer.** A smiley button next to the message
  field opens a picker with search, a recently-used tab, and the full
  emoji set read from the system's emoji dictionary (the `ibus-data`
  package) — nothing hardcoded. Click to insert; it stays open for
  repeated picks and closes on Escape or a click outside.
- **Emoji in messages are drawn larger than the words**, and a message
  that is nothing but emoji is drawn large and bubble-less, the way
  Messages does it.

### Fixed
- **Text looked uneven — some letters bold, some thin — on
  fractional-scale displays.** Qt's default native text carried subpixel
  antialiasing that the compositor smeared when it resampled the window
  between differently-scaled monitors. All text now uses curve rendering
  (greyscale vector outlines, exact at any scale).
- The composer no longer clips an emoji at its bottom edge.

### Changed
- The conversation text and the emoji picker are a little larger. The
  app now draws text in the desktop's font at the desktop size (no
  bundled font), so `fonts-inter` is no longer recommended.

## [0.15.0] — 2026-08-27

### Added
- **Phone vitals on the Status tab.** Battery percentage, updating live
  from the phone's Bluetooth battery service (the coarse HFP level
  fills in with a ~ when that is all there is); cellular carrier and
  signal, drawn as four bars the way the phone's own status bar shows
  it; and the model, translated from its identifier to the marketing
  name ("iPhone 17 Pro") through a table generated from libirecovery's
  device list — an identifier newer than the table displays as itself.
  The daemon's D-Bus surface grew a `GetPhoneStatus` method and a
  `PhoneStatusChanged` signal.
- **Low-battery notification**, once per dip below
  `IPHONEBRIDGE_LOW_BATTERY` (default 20%, 0 disables), with
  hysteresis so a reading hovering at the threshold cannot ring
  repeatedly.

### Known
- The signal-bar count mirrors what iOS sends over the hands-free
  link, which matches the phone's displayed bars as measured; if the
  two ever disagree at some level, that mapping is the suspect.

## [0.14.0] — 2026-08-27

### Added
- **Music tab.** Control whatever the iPhone is playing, for as long as
  its audio routes through this computer: album art, play/pause and
  skip, a position bar, absolute volume, and shuffle/repeat. BlueZ
  speaks the AVRCP protocol; the daemon watches its player objects and
  fetches each track's cover over the AVRCP image channel into a small
  on-disk cache. The artwork scales to fill the window. The daemon's
  D-Bus surface grew a `Media1` interface for other clients.

### Fixed
- A lower-case `IPHONEBRIDGE_MAC` silently broke the daemon's ANCS
  matching: BlueZ object paths carry the address upper-cased, and the
  daemon was the one derivation that didn't normalise. Every device
  path now comes from one shared helper.

### Known
- Playback controls exist only while the iPhone plays audio through
  this computer, and the position bar is display-only — AVRCP carries
  no seek.
- After a daemon restart mid-song, the current track shows no cover
  until the next track change: iOS only offers image handles once the
  image channel is connected, and never re-announces the current track.
- Whether shuffle and repeat take effect is up to the app playing on
  the phone; the rows only advance when the phone confirms the change.

## [0.13.0] — 2026-08-26

### Added
- **Dismiss notifications, both ways.** Hovering a card in the app's
  notification feed reveals a dismiss button (also on right-click);
  dismissing sends the ANCS negative action, so the notification clears
  from the iPhone's notification center too. Clearing one on the iPhone
  removes its card from the app and closes its desktop popup. The
  daemon's D-Bus interface grew a `DismissNotification` method and an
  `AncsDismissed` signal for this.

### Fixed
- **The Status page claimed system notifications were working while the
  phone was disconnected.** BlueZ keeps a bonded device's
  characteristics, and accepts a subscription on them, with the device
  gone, so the subscription alone proved nothing; the check now also
  requires the phone to be connected.

### Known
- Dismissing from the app reaches the phone only for notifications from
  the current BLE connection — ANCS numbers them per connection, so a
  card from before the last reconnect cannot be addressed remotely and
  is removed from this computer only. It always leaves the app.

## [0.12.1] — 2026-08-26

### Fixed
- **The man pages said 0.11.0.** Their `.TH` lines hardcoded a version,
  making them an extra place the version lived, and the 0.12.0 bump
  missed it. The version and date are now substituted from
  `debian/changelog` at build time, so the pages can no longer drift.

## [0.12.0] — 2026-08-26

Per-app notifications, for real this time. Every release so far shipped
ANCS support that could not actually be reached on current systems; this
one closes the whole chain, and `iphonebridge doctor` now checks each
link of it.

### Fixed
- **`ancs-enable` undid itself.** It edited `LastUsedBearer=le` in the
  stored bond and cycled the connection — but the iPhone re-establishes
  classic Bluetooth within seconds of any restart, and BlueZ writes that
  bearer straight back over the edit. Measured live: the file read `le`
  after the helper and `bredr` after the cycle, every time. As shipped in
  every previous release, the command could not enable ANCS.
- The CLI's help no longer claims the project is for Pop!_OS only.

### Changed
- **`ancs-enable` now steers the connection itself**: disconnect, set
  BlueZ's `Device1.PreferredBearer` to `le`, reconnect, and wait for the
  phone's ANCS service to appear. No sudo, no file edits, idempotent. It
  needs BlueZ's experimental interfaces (`[General] Experimental = true`
  in `/etc/bluetooth/main.conf`); when they are off it prints the exact
  commands to turn them on. On the first BLE connection, iOS asks for
  permission with an **allow-notifications prompt on the phone** —
  current iOS grants ANCS that way, not with the third Bluetooth toggle
  older documentation promised.
- The compose button is drawn at a legible size, snug in its bar.

### Added
- **`doctor` checks ANCS**: a live BLE-advertising probe (register and
  release a throwaway advert — this catches a BlueZ 5.85 packaging bug
  that rejects every advertisement, and names the fix document), and a
  bond check reading whether the iPhone actually exposes the ANCS
  service.
- **Man pages** for `iphonebridge(1)` and `iphonebridge-ui(1)`. The
  package now builds lintian-clean.
- `packaging/bluez-adv-fix.md`: diagnosis and a patched-package
  walkthrough for the BlueZ 5.85 bug that rejects all LE advertising
  registration on strict kernels, without which the ANCS solicitation
  never reaches the air.

### Known
- ANCS needs an adapter whose firmware can form a BLE bond with the
  iPhone: Intel chipsets (AX-series, BE200 confirmed) can; Realtek and
  every USB dongle tested cannot. Messages, contacts and calls work on
  any adapter.

## [0.11.0] — 2026-08-26

A design pass over the Qt app. 0.10.0 shipped it deliberately unstyled;
this gives it the Apple look the GTK version had, and fixes the text being
too small to read comfortably.

Upgrading pulls in `fonts-inter` as a Recommends. Without it the interface
falls back to the desktop's own sans and everything still works.

### Changed
- **The interface is styled after Apple's**: iOS system colours in both
  light and dark, message bubbles, a grouped conversation list with inset
  separators, and a segmented control in place of tabs. Every screen uses
  one grouped-list language rather than three different ones.
- **Sizes follow the desktop's font.** They were fixed pixels before,
  which overrode the size chosen for every other application — on a 10pt
  desktop this set captions at 7.5pt and message text at 9.8pt, smaller
  than the system UI font when the message should be the largest thing on
  screen. Row heights and fields scale with the text, so a larger desktop
  font no longer clips its own rows.
- **Emoji are legible.** They are drawn at the text size, which at a size
  comfortable for a sentence left them too small to make out. Emoji inside
  a message are now set larger than the words around them, and a message
  that is nothing but a few emoji is drawn large and without a bubble.
- **The Setup tab is now Status**, because nothing on it sets anything up.
  It is a settings-style grouped list: a label and a short value per row,
  with anything that needs explaining as a footer under its group. Only a
  problem is coloured — a screen where everything is marked is a screen
  nobody reads.
- **Notifications are grouped by the app that sent them**, with the
  headline and the message on separate lines. They were previously joined
  with a dash, which threw away the only structure the phone gives us.
- **Calls** are grouped cards, and Hang up all is its own action rather
  than a control beside a heading.
- **The compose button is an icon** at the top of the conversation list,
  with its name in the tooltip and for screen readers.
- Deleting a conversation or a message is offered as a red **Delete** with
  a trash mark, and the menu no longer takes its highlight colour from the
  desktop's Quick Controls style.

### Fixed
- **Starting a new conversation left the previous one on screen** and
  still highlighted in the list, so the To field looked like it was about
  to reply into that thread. Nothing was ever sent to the wrong place; the
  screen said otherwise.
- **Sending a composed message showed the previous conversation for a
  frame** before the new one appeared. The view was leaving compose mode
  on a guess that was already true of the conversation last opened, rather
  than waiting for the new one to be open.

### Known
- **The app is not single-instance.** It takes no D-Bus name, so running
  `iphonebridge-ui` twice gives two windows instead of raising the first.

## [0.10.0] — 2026-08-25

The desktop app is rebuilt on Qt 6 / QML. The daemon is untouched, so
messages, contacts and calls work exactly as before — what changes is the
app you read them in, and the packages it needs.

Upgrading swaps `gir1.2-gtk-4.0` and `gir1.2-adw-1` for `python3-pyqt6`,
`python3-dbus.mainloop.pyqt6` and the QtQuick QML runtime modules. apt
pulls the new ones in; the old ones are left behind and can be removed if
nothing else on the system wants them.

### Changed
- **The desktop app is Qt 6 / QML.** The GTK message view would not follow
  new messages, and would not scroll down until nudged upwards first. Seven
  attempts failed: every measurement reachable from Python — adjustment
  value, extent, row bounds, a settle re-check — reported the view correctly
  parked at the bottom with the newest row inside the viewport, while the
  screen showed otherwise. That is a rendering fault below the level any of
  those measurements can see. A QML ListView is built for exactly this shape
  of view, and the port was gated on proving that before any of the app was
  rewritten.
- **Message and app notifications clear themselves after ten seconds.** They
  used to stay until dismissed, deliberately: dismissing one is what tells
  the iPhone you read the message. That coupling survives, because the
  notification spec distinguishes the two — expiry closes with reason 1,
  dismissal with reason 2, and only reason 2 is propagated. A popup nobody
  attended to therefore leaves the message unread on the phone, which is the
  honest reading of it. Set `IPHONEBRIDGE_NOTIFY_EXPIRE_MS=0` in
  `~/.config/iphonebridge/local.env` for the old behaviour. Incoming-call
  popups still never expire; they close when the call is answered or ends.
- **Conversations are grouped by address, not by what they are labelled.**
  A contact label is not proof of identity — two people can share one — so a
  label now only merges two threads when doing so would not put two
  different numbers together, and a label seen against a second number stops
  merging anything at all. The invariant, checked inside the merge itself, is
  that a thread never holds two different numbers, because a thread holding
  two people's numbers means a reply can leave for the wrong person.

### Added
- **Hang up all**, on the Calls tab. The daemon has exposed `HangupAll`
  since calls landed and nothing in the UI reached it; per-call buttons only
  exist while a call does, so there was no sign the app could end one.

### Fixed
- **Texting your own number produced two conversations.** The outgoing copy
  carried the digits the composer had, labelled from your own contact card;
  the copy that came back carried E.164 and was labelled "My Number".
  Neither the label nor the exact digits matched across the pair. Exactly one
  country code is now folded, and only where the string proves it — an
  explicit leading `+1` on eleven digits, which can only be a country code
  because NANP national numbers are ten. Nothing looser: `+52 1 628 555 0138`
  ends in the same ten digits as the NANP number `628 555 0138`, and a bare
  leading `1` also begins an eleven-digit Chinese mobile.
- A reply now goes to whoever the conversation most recently corresponded
  with, rather than to whatever spelling the thread happened to be created
  with.

### Known
- **The app is unstyled.** 0.9.x had an Apple-styled GTK front end; this one
  uses QtQuick Controls' stock look. It follows your desktop's light/dark
  setting, but the iOS palette, bubble shaping and spacing rhythm have not
  been reapplied yet. That is the next piece of work.
- **The app is no longer single-instance.** It takes no D-Bus name, so
  running `iphonebridge-ui` twice gives two windows instead of raising the
  first.

## [0.9.1] — 2026-08-25

Three message-loss and message-leak fixes. 0.9.0 silently drops repeated
confirmation codes, so upgrading is worth doing promptly.

### Fixed
- **Confirmation codes were silently dropped.** BlueZ exports a live MNS
  push with no `Timestamp`, so a message's key collapsed to
  `(sender, first 40 characters of body)`. In a confirmation code
  everything but the trailing code is identical, and the code sits past
  that prefix, so every code from a sender keyed the same: the first
  arrived and every one after it vanished with no error. Deleting one made
  it permanent, because the tombstone kept matching. Keys now fall back to
  the arrival time, which is the rule the UI already used for ordering.
- **The inbox sweep duplicated messages from iMessage senders**, storing
  the copy truncated at 128 characters. iOS appends a parenthesised MAP
  marker to the originator address in a bMessage vCard — `(smsft)` for an
  SMS forwarded from a paired phone — while the folder listing omits it.
  One person therefore had two identities: two conversations in the app,
  and pushes the sweep could not recognise as already logged. The marker
  is now stripped at the parser and canonicalised in the key, and stored
  keys normalise onto the clean spelling so existing tombstones still
  resolve.
- Marking a thread read no longer fails to reach the iPhone for those
  senders, which was the same mismatch: the path registry was keyed on one
  spelling and the message on the other.

### Security
- **Verification codes are no longer written to the journal.** The
  clipboard sink named the code in both its success line and its
  no-clipboard-tool warning, putting live one-time credentials into a
  persisted, broadly readable log. Both now report only the code's length;
  the value still reaches the clipboard and the desktop notification.
- Message content is out of the journal generally. `sms_received`,
  `sms_sent` and ANCS events logged sender names and the first 40 to 80
  characters of every body at INFO; that moves to DEBUG. Delivery stays
  visible at INFO through content-free lines carrying the message handle
  and a length, and the dedupe skip moves up to INFO so a suppressed
  message and a transfer that never completed are no longer
  indistinguishable.
- A source-wide test walks the AST of `src/` and fails if any log call
  above DEBUG passes message content or a one-time code.

## [0.9.0] — 2026-08-25

### Added
- **The app now looks like the phone it bridges.** The UI is restyled
  after Messages, Phone, and iOS Settings: rounded bubbles in iMessage
  blue and grey, a centred day rule instead of a timestamp on every
  bubble, runs from one sender tightened to 2px, an
  `Adw.NavigationSplitView` conversation list with relative stamps, a
  segmented section switcher, a pill composer with a circular send
  button, green and red circular call buttons, and notification cards.
  All of it in both colour schemes, driven by a token system in the new
  `src/iphonebridge/ui/style.css`.
- **A conversation shows the state of the Bluetooth link carrying it**, as
  a green or amber dot beside quiet secondary text in the conversation
  header. Driven by availability changes and message traffic rather than
  polled: the daemon's `IsHealthy` blocks the main loop for up to 5s on a
  bad link.
- **Read-state syncs in both directions.** Opening a conversation marks it
  read and writes the MAP read flag back to the phone, which iOS honours
  (unlike the delete flag). Reading on the phone clears the unread dot in
  the app. New `Messages1.MarkRead(keys)`, and the `MessageSeen` signal is
  now actually emitted. Conversation rows carry an accent dot when they
  hold something unread.
- `screenshots/`, twelve images across six views in both schemes, plus the
  `seed.py`/`shoot.py` pair that regenerates them from synthetic data.
  Neither the images nor the scripts are packaged.

### Changed
- **BREAKING: every timestamp is stored in UTC.** A local offset is
  unambiguous to a parser but wrong as storage: carry the machine across a
  timezone mid-conversation and the offset changes under you, so lexical
  order stops matching real order inside one log. `parse_map_timestamp`
  now returns UTC, which changes its published contract.
- Message keys normalise their timestamp to UTC before hashing, so a key
  identifies an instant rather than a spelling of one, and tombstones
  written before this release keep matching. No file rewrite: 29 of 32
  tombstones were re-spelled on read in testing, none orphaned.
- `parse_map_timestamp` honours an explicit `Z` or `±HHMM` suffix instead
  of discarding it. iOS sends the bare form, which MAP defines as the
  phone's local time.

### Fixed
- **Replies were appended in the wrong place.** An incoming message has no
  MAP timestamp and fell back to `seen_at` in UTC, while a sent message
  carried a local-offset `timestamp`. The UI ordered the raw ISO strings,
  and "09:31-05:00" sorts before "14:30+00:00" despite being later, so
  every reply sorted to the top of its thread. Ordering now compares
  parsed instants.
- **Every daemon restart duplicated the received messages.** BlueZ exports
  an MNS-pushed message with no `Timestamp` property, so the pushed copy
  keyed on an empty timestamp while the listing copy keyed on the real
  send time, and dedupe could not match them. The guard now pairs the two
  fidelities on sender and body prefix within a delivery window. A
  loosely-matched message is also recorded, because `ListMessages` makes
  obexd export the objects and the resulting `InterfacesAdded` signals
  queue behind the sweep, so every listed message is offered to the guard
  twice in one startup.
- **The delete menu had invisible text in light mode.** The popover is
  parented to its row, so the selected-conversation rule painted the
  popover's own label white. Dark mode masked it.
- The compose button read as a fourth window control. It sat at the end of
  the header, which works on macOS because window controls are on the
  left; on Linux they are on the right. Moved to the start, over the
  sidebar.
- The notifications empty state drew a 128px icon that dominated the pane.
- The four tab icons stopped being drawn when the switcher moved to an
  inline view switcher set to labels only.

## [0.8.0] — 2026-08-25

### Added
- **Delete messages and conversations from local history.** Right-click a
  conversation or a message bubble in the app. New
  `Messages1.DeleteLocal(keys)` rewrites the event log and records
  tombstones, so a deleted message is not re-added by the startup inbox
  sweep while it is still on the phone. Local only, and the app says so:
  iOS accepts and ignores the MAP `Deleted` flag.
- Uninstall script for the deb install (`packaging/deb/uninstall.sh`),
  with `--dry-run`, `--keep-data`, and `--keep-hfp`.
- Release process and end-user install instructions in the docs.

### Fixed
- **Messages went to the wrong number.** The recipient was built by
  prefixing "+" to the digits stored in the contacts cache, so a contact
  without a country code became a foreign address: "+" plus a 10-digit
  US number is a Netherlands number. 161 of 348 numbers in a real
  phonebook were affected. The cache now keeps the raw phone string and
  restores "+" only when the contact carried one.
- **Every swept message appeared twice**, once truncated and once
  complete. The MAP folder listing cuts message text at ~125 characters
  while a bMessage download carries it whole, so the two paths logged
  different bodies for the same message and dedupe never matched.
  Messages are now keyed by a body prefix, inside the truncation point.

### Documented
- Deletions do not sync in either direction, with the mechanism for each
  (measured on iOS 26.6.1).

## [0.7.0] — 2026-08-24

### Added
- **Single `.deb` package**: one `apt install` ships the daemon, CLI, GTK
  app, systemd user unit, desktop entry, icon, metainfo, the ANCS helper,
  and group-based sudoers rules. Build and install instructions in
  `packaging/deb/README.md` (self-contained, including uninstall).
- Conversation history is seeded at startup from the inbox window iOS
  serves over Bluetooth (~10 messages), so a fresh install no longer
  shows an empty Messages tab. Logged to the JSONL sink only — no
  notification or clipboard popups — deduplicated against MNS
  re-announcements, and written oldest-first.
- Glossary in the README (CoD, BlueZ, obexd, OBEX, MAP/MNS, bMessage,
  PBAP, ANCS, HFP/oFono, btmgmt).

### Fixed
- **btmgmt hung forever when run from a service.** It registers stdin in
  its epoll loop, and `/dev/null` — the stdin of every systemd service
  and `subprocess.run` call — is not pollable, so it slept without ever
  opening the management socket. Every "adapter wedge" and "settling
  window" observed while debugging the adapter class was this one bug.
  The adapter class now sets itself at boot, in milliseconds.
- The daemon claims its D-Bus name before the first MAP/PBAP attempt, so
  the app and CLI can reach it during the minute the iPhone may take to
  reconnect at login; the app also watches the name's owner and clears
  its "not reachable" banner without a manual Recheck.
- Conversations order by timestamp rather than ingestion order, so no
  log ordering can invert a thread.

### Changed
- New app icon: a white speech bubble with the Bluetooth rune on an
  iMessage-blue gradient.
- README installation is split into two labeled options (the `.deb` for
  apt-family distros, from source for everything else and for
  development) with a warning against mixing them.

## [0.6.0] — 2026-08-24

### Added
- Start a new conversation from the app: a compose button on the Messages
  tab opens a To: field (number, contact name, or vanity number) over the
  normal compose box; the sent message creates and selects the thread.
- Contact-name autocomplete in the Calls dialer and the new-conversation
  To: field — accent-insensitive, prefix-ranked, popover sized to the
  match list.
- Vanity number dialing (1 (800) MYAPPLE) in the Calls tab and CLI;
  Dial sanitizes formatted numbers to what oFono accepts, fixing
  "+1 555-123-4567"-style input that always failed.
- Setup tab marks which iPhone toggles are actually working, backed by a
  new Messages1.GetStatus D-Bus method (additive).
- Bundled-icon support: SVGs in ui/icons/ resolve like stock theme icons.

### Fixed
- The daemon no longer re-logs (and re-notifies) the whole inbox on
  every obexd restart — six restarts had produced six copies of every
  message in conversation history.
- Contact search: deterministic prefix-first ordering (was set-ordered,
  randomly hiding matches), accent folding (67 accented contacts were
  unfindable), and popover rendering/resize fixes for real typing.
- Default window size fits the whole Setup tab.

### Removed
- The abandoned Flatpak draft; the packaging plan is a single .deb
  shipping daemon, CLI, and UI.


## [0.5.0] — 2026-08-23

First release of the hard fork of
[gabrielmeir53/iphonebridge](https://github.com/gabrielmeir53/iphonebridge),
forked at v0.4.2 and maintained at
[santisbon/iphonebridge](https://github.com/santisbon/iphonebridge).

### Breaking
- D-Bus bus name, object path, interfaces, error names, and app ID renamed
  from `com.gabriel.*` to `me.santisbon.*`; desktop entry, icon, metainfo,
  and flatpak manifest files renamed to match.

### Added
- `Messages1.RefreshContacts` D-Bus method; `contacts-sync` asks the
  running daemon instead of tearing down its OBEX sessions.
- iMessage senders addressed by Apple ID email now resolve to contact
  names: EMAIL extracted from bMessage vCards, `emails` table in the
  contacts cache, email-aware `resolve()`, UI fallback.
- Session health check: the daemon detects MAP/PBAP sessions dying under
  it (re-pair, obexd restart, iPhone timeout), drops to DEGRADED, and
  reopens automatically; `IsHealthy` probes the link instead of
  null-checking.
- `workflow_dispatch` trigger on CI.

### Fixed
- sudoers rule hardcoded the original author's username; now rendered
  from $SUDO_USER with the btmgmt path resolved and the rendered file
  visudo-checked.
- systemd unit hardcoded the author's clone path; now an @INSTALL_DIR@
  placeholder substituted at install.
- Daemon crash-looped at startup when oFono was absent.
- BLE advert registration reported success it couldn't verify
  (ActiveInstances is adapter-wide); now async with honest callbacks,
  cutting startup from ~12s to under 2s.
- Unescaped ampersand blanked the "SMS & iMessage" subtitle in the app.

### Docs
- README: KDE Plasma throughout, conda-venv trap, install restructure
  (adapter class as its own step, placeholder-substituted unit install),
  desktop-launcher install, "Working on the code" section, accuracy pass.

## [0.4.2] — 2026-05-20

### Verification codes auto-copied to the clipboard

- When an incoming text carries a one-time / 2FA code, the daemon detects it
  and copies it straight to the system clipboard, with a short "Code copied"
  notification — paste with Ctrl+V, no reaching for the phone. New
  `ClipboardSink`.
- Detection requires a verification keyword *and* a 4-8 digit number, so an
  ordinary text that just happens to contain a number doesn't trigger.
- Uses `wl-copy` (Wayland) or `xclip` / `xsel` (X11) — install `wl-clipboard`
  for the Wayland path.

## [0.4.1] — 2026-05-20

### Sent messages in conversation history

- The daemon now records every message sent through iphonebridge (the UI
  compose box or `iphonebridge sms-send`) to `events.jsonl` as a `sms_sent`
  event, and broadcasts a `MessageSent` signal on `Events1`. The UI threads
  these in, so a conversation shows both sides — incoming **and** the replies
  you sent from the desktop.
- No desktop notification fires for your own sent messages.
- Note: messages composed on the iPhone itself remain invisible — iOS does
  not expose sent content over MAP (the `sent` folder is empty, and no MNS
  push fires for outgoing). This was verified empirically; see the commit.

## [0.4.0] — 2026-05-20

### Phase 2d — GTK4 / libadwaita desktop app

- **`iphonebridge-ui`** — a standalone GTK4 / libadwaita app, separate from
  the daemon, talking to it over D-Bus. Four surfaces:
  - **Messages** — SMS/iMessage threads with history and a compose box
  - **Notifications** — a live feed of per-app ANCS notifications
  - **Calls** — a dialer plus answer / hang-up controls for active calls
  - **Setup** — daemon health, data counts, and the iPhone-toggle checklist
- New `src/iphonebridge/ui/` package; `DaemonClient` subscribes to the
  daemon's live signals and reads history from `events.jsonl`.
- Daemon broadcasts a live event feed on a new D-Bus interface
  `com.gabriel.iphonebridge.Events1` (`MessageReceived`, `MessageSeen`,
  `AncsNotification` signals) for the UI to consume.
- `data/` — `.desktop` entry, AppStream metainfo, and an app icon.

## [0.3.0] — 2026-05-20

### Phase 2c — HFP Hands-Free calls

- **Take and place iPhone calls on the laptop.** New `src/iphonebridge/hfp/`
  subsystem: call control runs through oFono (`org.ofono`, system bus), and
  call audio (SCO) rides PipeWire's oFono HFP backend.
- Incoming calls raise a desktop notification with **Answer / Decline**
  buttons; caller ID is resolved against the contacts cache.
- New CLI: `call <number|contact>`, `hangup`, `calls`, and `hfp-enable`
  (writes the WirePlumber config that routes HFP through oFono).
- New D-Bus interface `com.gabriel.iphonebridge.Calls1` — `Dial`,
  `AnswerCall`, `HangupCall`, `HangupAll`, `ListCalls`, and a
  `CallStateChanged` signal.
- Daemon: sinks now initialise independently of the MAP/PBAP sessions, so
  ANCS and call notifications reach the desktop even in degraded mode.
- Empirically confirmed against iPhone 16 Pro Max / iOS 26.5 — including
  **3/3 reliable outgoing dials**, which overturns the old "HFP HF can't
  reliably ATD on iPhone" assumption. See `spike/05b_hfp_ofono.py` and the
  HFP addendum in `spike/RESULTS.md`.
- `pyproject.toml`: `testpaths = ["tests"]` so a bare `pytest` no longer
  recurses (and hangs on) the whole repo tree.

## [0.1.0] — 2026-05-19

First tagged release. Working iphonebridge daemon on Pop!_OS 24.04
against iPhone 16 Pro Max running iOS 26.5.

### Confirmed working
- Real-time SMS + iMessage notifications via MAP MNS push
- Outgoing SMS + iMessage send via MAP `PushMessage` — iOS auto-routes
  as iMessage when the recipient is iMessage-capable
- 1000+ contacts pulled via PBAP, cached in SQLite, name-resolved for
  incoming messages
- systemd user service for autostart, graceful degradation when iPhone
  toggles are off, automatic retry every 60s
- DBus service `com.gabriel.iphonebridge.Messages1` with Send,
  ListRecent, IsHealthy methods
- CLI: `run`, `doctor`, `pair-setup`, `sms-list`, `sms-send`,
  `contacts-sync`, `version`

### Documented constraints (won't change)
- No iMessage attachments / reactions / read receipts / typing
  indicators (MAP doesn't expose them)
- No group iMessage / MMS / RCS (MAP is 1:1 only)
- No outgoing call audio routing (HFP HF role — Phase 2c)

## Early development notes (2026-05-19, upstream)

### Project-defining discoveries (2026-05-19, post-launch)

- **Incoming iMessage IS exposed via MAP on iOS 26.5 / iPhone 16 Pro Max**, labeled as `Type: sms-gsm` indistinguishably from SMS. This contradicts every prior Bluetooth-on-Linux writeup. Verified: sender (Contact B, confirmed iMessage thread, both on iPhone) sent "test-iphonebridge-XYZ123" → daemon received and rendered the body within ~2s.

- **Outgoing iMessage via MAP `PushMessage` ALSO works.** Tested via `spike/07_map_send.py`: constructed a minimal bMessage (originator + BENV-wrapped recipient VCARD), called `MessageAccess1.PushMessage(sourcefile, "telecom/msg/outbox", {})` — transfer completed, the iPhone's outgoing bubble appeared **blue** (iMessage) in the recipient thread.

Together: **iphonebridge is potentially the first free open-source Linux iMessage bridge that does not require a Mac relay**. README and RESULTS.md updated accordingly.

### Phase 1 — MVP daemon (2026-05-19)
- Working iphonebridge daemon: BLE-advert / CoD startup dance, long-lived MAP + PBAP sessions, MAP MNS push subscription, bMessage parsing, SQLite contacts cache, libnotify + JSONL sinks.
- Typer CLI: `run`, `doctor`, `sms-list`, `contacts-sync`, `version`.
- systemd user service for auto-start.
- sudoers.d entry (`install-cod-sudoers.sh`) for passwordless `btmgmt class 4 8` so CoD survives reboots.
- End-to-end verified: SMS from a known contact arrives as a GNOME desktop notification within ~20 ms of the iPhone push.

### Phase 0 — Empirical spike (2026-05-19)
- Confirmed against iPhone 16 Pro Max / iOS 26.5: MAP read ✓, MAP MNS push ✓, PBAP (1957 contacts) ✓, HFP HF role partial (needs WirePlumber config work), ANCS deferred (needs BLE-only pairing flow incompatible with the BR/EDR pair MAP/PBAP need).
- Documented non-obvious findings in `spike/RESULTS.md`: the hidden-toggle dance, single-OBEX-session-per-fresh-obexd, SMS body in `Subject`, PBAP `Select` vs `SetFolder`, BR/EDR-vs-BLE pairing mutex for ANCS.
