# Digital layer

Technology brings the Professor and the world to life with minimal screen time. Build only after the storyline and Stage 3 communication requirements are fixed. Do not overengineer.

## Audio

- Prerecorded only (no live conversational AI), for full control of continuity and content.
- ElevenLabs: one consistent original voice for the Professor; a second for Rowan (see `04-characters.md`).
- A call every day (Nick, 8 Dec). Each travel call names where the Professor is and links it to that night's story. Calls of 20 to 90 seconds, plus the recap.
- Every Professor call from Day 10 except Day 17 opens with a short mumbled recap of the case, weighted to the last two days (rule in `04-characters.md`).
- Forms: incoming calls, voicemails, expedition updates, interrupted messages, congratulations, gentle warnings, final briefing.
- Atmosphere: phone distortion, radio interference, rain, jungle, laboratory, distant trains, rustling maps, a disconnect click.
- Some transmissions at dinner time rather than breakfast.

## AI imagery

- Consistent visual identity for the Professor (and a young Thistlewick and Rowan for the 1976 and 1984 photos).
- Use photos of the real props as references: the Professor with the actual mortar, examining the actual chess pieces, the Stone on his desk, the Engine's original design, a figure in the background, deliberate hidden clues.
- Printed as physical photographs, labelled and placed in envelopes or evidence bags. Children should recognise the objects when they find them.

## Communications terminal (this Laravel app)

A communication device, not a game.

- Child device: incoming-call screen with accept/decline, Professor portrait, audio playback (starts on Accept to satisfy autoplay rules), simple terminal with occasional password entry, incoming evidence photograph, emergency transmissions.
- Parent panel: pick a prerecorded transmission, trigger a call on the other device, play sound effects, unlock a message, show a photograph, trigger the final call.
- Transport: Livewire polling every 2 seconds (decided; no Reverb).

### Built (30 Nov)

- `/terminal` (the iPad): dark until a call rings. UK double-ring tone (synthesised), caller portrait, green Answer only (no Decline, so a call can't be refused by accident). Audio starts on Answer, then "Transmission ended" and back to dark. Tap "Arm terminal" once after loading: this unlocks sound, keeps the screen awake and goes full screen.
- `/control` (Nick's phone): lists every planned call by day with a Ring button. Shows whether the iPad is online and armed, the live call status, a Hang up button and recent calls. An unanswered call stops after 90 seconds.
- Calls are defined in `app/Enums/CallScript.php`. Audio goes in `public/audio/calls/<call-key>.mp3`; portraits go in `public/images/callers/{professor,rowan,both}.jpg` (initials show until then).
- No login (decided 30 Nov): `/terminal` and `/control` are open to anyone with the URL. Registration stays closed unless `MERIDIAN_REGISTRATION_OPEN=true`.
- Not built yet: photographs, password entry, sound effects.
- **Not wanted:** dashboards, scores, digital inventories, achievements, games.
