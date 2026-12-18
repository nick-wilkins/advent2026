# Daily mission plan (Stage 3)

The 24-day schedule. Each day's print pack (`docs/meridian/print/day-NN.pdf`) starts with a parent card that repeats the setup, codes and answers below, so on the night you only need the envelope.

## How a day works

- **The night before:** open the day's envelope, cut out anything not yet cut, reset the two padlocks to the day's codes, put things where the parent card says, and arm the iPad if there's a call. Most nights take under 5 minutes.
- **Morning:** basket on the kitchen table. On call days, press Ring on `/control` once they find it. School-day missions take 20 minutes at most.
- **Padlock box:** each child solves their own 3-digit code. Both padlocks hold the shared box. When the prize is too big for the box, the box holds a sealed **location note** instead.
- **Outbox:** on Outbox days, slips go back in the basket. The next letter has a handwritten P.S. line for Nick to answer something each child wrote (30 seconds).
- **Story at bedtime (optional):** on route days the Professor names a story from the Atlas. No puzzle depends on having read it.

## Recurring mechanics (reuse, don't reinvent)

| Mechanic | First used | Equipment |
|---|---|---|
| Wool trails | Day 1 | B01, B02 |
| Magnifier micro-print | Day 2 | Kit magnifying glass |
| Mirror writing | Day 3 | B09 mirrors |
| Red-lens noise | Day 4 | B10 red squares in printed frames |
| Multiple-choice evidence forms | Day 6 | Print |
| The Order cipher wheel (10 symbols to digits) | Day 7 | C05 card, B13 split pins |
| Cross-out logic log (clues from the board) | Day 8 | Print, pencil |
| UV writing on note-envelope labels | Day 9 | Kit UV pen and light |
| Location notes | Day 10 | Print |
| Science test with a code on the answer | Days 11, 15, 16 | Household, kit |
| Rowan's number broadcast | Day 18 | iPad call |
| Chamber-floor placement | Day 19 | A09 figures, printed 8x8 board |

## Codes at a glance

| Day | Blue | Orange | Mechanic |
|---|---|---|---|
| 2 | 417 | 283 | Magnifier micro-print |
| 4 | 952 | 614 | Red lens |
| 6 | 738 | 125 | Evidence form |
| 7 | 360 | 847 | Cipher wheel |
| 8 | 258 | 136 | Captain's log cross-out, then cipher wheel |
| 9 | 804 | 172 | UV on the envelope label |
| 10 | 643 | 433 | Mirror questions answered from the board and journals |
| 11 | 179 | 402 | Float test (egg in salt water) |
| 12 | 365 | 947 | The Professor reads them out in the call |
| 14 | 526 | 391 | Red lens reveals Order symbols, then cipher wheel (Blue's KEY is hidden in red too) |
| 15 | 815 | 264 | Iodine invisible writing, then put the digits in order |
| 16 | 437 | 780 | pH strips, then a feather key (sums for Blue, counting for Orange) |
| 17 | 729 | 584 | Three sums on a boarding pass |
| 18 | 962 | 153 | Rowan's broadcast |
| 19 | 248 | 619 | Chamber floor: compass walks (Blue), pictures (Orange) |
| 20 | 571 | 386 | The Engine: cup discs in Order symbols, each with the other agent's KEY (scratch-off backup on blueprints) |
| 24 | 050 | 024 | Finale trails ("fifty years", "the 24th") |

## Calls (iPad terminal)

| Day | Call | Caller | When |
|---|---|---|---|
| 1 | Recruitment | Professor | Morning |
| 2 | The Field Kit | Professor | Morning, when they find the basket |
| 3 | About that parcel | Professor | Morning |
| 4 | My old lenses | Professor | Morning |
| 5 | The evidence box | Professor | When they find the taped box, before they open it |
| 6 | The thief wants to be followed | Professor | After the box opens |
| 7 | Arrived in Prague | Professor | Morning |
| 8 | What we know (case recap, the Engine explained) | Professor | Morning |
| 9 | Lamp-ink | Professor | Morning, when they find the basket |
| 10 | My mortar! | Professor | After they find the mortar |
| 12 | Jaipur, 1984 | Professor | After the photo is complete |
| 17 | The story so far | Professor | Morning, when they find the basket |
| 17 | Tonight. Together. | Professor | At dinner, before they open the parcel |
| 18 | R.A. speaks | Rowan | Morning (contains the codes) |
| 20 | The Engine runs | Professor | After the first full run |
| 22 | We talked for three hours | Professor | Before the build |
| 23 | Safe travels | Professor | In the car or on arrival |
| 24 | Final briefing | Professor | Start of the finale |
| 24 | The Keepers | Both | After the Stone is lifted |

From Day 10 the Professor's calls open with a mumbled recap of the case, except Day 17, which tells it straight (see `04-characters.md`); when a day's story changes, update the recap in the next two days' calls too.

Scripts: `docs/meridian/calls/<call-key>.txt`. Render: `docs/meridian/calls/render.sh <call-key>`.

---

## Chapter I: Recruitment (1 to 6)

### Day 1, Tue 1 Dec: Recruitment
Fully specified in `print/day-01.pdf`. Call, two wool trails to the field journals, before and after study photographs, oath slips in the Outbox. No padlock.

### Day 2, Wed 2 Dec: The Field Kit (padlock)
- **Basket:** the detective kit (A07) with a luggage tag "Order Field Kit, property of both agents", the Atlas (A01) with a bookmark letter, two short letters (Blue, Orange) answering their oaths with a P.S. line for Nick, two specimen cards.
- **Call:** "The Field Kit" when they find the basket (oaths received, Agents Black and White the cats, why he's called Thistlewick, packing a bag to follow a lead).
- **Challenge:** each specimen card is an engraved compass rose. Hidden in the engraving is tiny writing; with the kit's magnifying glass they find their 3 digits (Orange's digits are larger and fewer decoys).
- **Box:** the two field mirrors (B09) and a note: "Every explorer needs to see behind them."
- **Then:** fingerprint their own agent cards with the ink pad (kit). Agent cards go in their journals.
- **Story:** the Atlas letter explains the scroll labels on the map are places the Order has been.
- **Setup (3 min):** reset locks, fill box, basket.

### Day 3, Thu 3 Dec: The sealed parcel
- **Basket:** the sealed parcel (A05, see `05-objects-and-mechanics.md`) with a label "To Agent Blue and Agent Orange. Do not open." Two mirror-writing cards.
- **Call:** "About that parcel" (rattled: don't open it, Rule of Two, he doesn't know who sent it).
- **Challenge:** each mirror card names a hiding place. Blue: "LOOK UNDER THE SOFA CUSHIONS". Orange (two big words): "IN THE FRIDGE". Each finds an evidence bag with a new study photograph:
  - Blue: "The window, 28 Nov": latched from the inside, a dusty sill with no marks.
  - Orange: "The case lock, 28 Nov": the tiny key still in the lock, not a scratch.
- **Point:** nothing was forced. They don't need to say so yet.
- **Setup (3 min):** two evidence bags hidden, parcel and cards in basket, iPad armed.

### Day 4, Fri 4 Dec: Thistlewick's lenses (padlock)
- **Basket:** a letter "My lenses from 1976. Red, because I was Agent Red." Two red lenses (B10) in printed card frames. Two red-noise cards.
- **Challenge:** the red lens reveals each child's digits hidden in red scribble.
- **Box:** a biscuit each (shortbread) and Biscuit Ranking card No. 1: "Scotland. Shortbread. 8/10. Humphrey ate the rest."
- **Setup (3 min):** frame lenses tonight (glue squares into frames), reset locks, biscuits in box.

### Day 5, Sat 5 Dec: The evidence box (weekend, about 40 min)
- **Basket:** a taped box marked EVIDENCE, STUDY, 28 NOV with caution tape (kit). Inside: evidence markers, the Incident Board header card, both earlier study photos as copies for the board, a "case file" card for each child.
- **Morning:** set up the **Incident Board** (corkboard) in the kitchen. Pin the study photos. Tape off "the scene" (the basket) with caution tape.
- **The footprint:** Nick makes one cornflour shoe print on a dark tray or mat by the basket (a large adult shoe, not Nick's usual). Blue measures the length; Orange measures the width; together they read the height from the printed footprint chart. **They got 1.95 m**; every later clue uses 1.95 m.
- **Finds:** Orange's evidence bag holds **torn photo piece 1** (left: a pink palace wall, a boy's elbow and hat). Blue's holds **the lifted print**: a card with a fingerprint "lifted from the case, 28 Nov".
- **Setup (10 min):** corkboard up, evidence box packed, footprint made in the morning before they come down or the night before on a tray.

### Day 6, Sun 6 Dec: The thief wants to be followed (padlock, revelation 1)
- **Basket:** a letter from the Professor with **his own fingerprint card** "to rule me out". Two evidence forms.
- **Challenge:** compare the lifted print with their own (agent cards) and the Professor's. It matches nobody. The evidence form asks three questions each (Blue in words, Orange with pictures); each answer has a digit. Was the window forced? Was the lock forced? Does the print match the Professor?
- **Box:** **R.A.'s first note**, hidden in red noise: "Good. You found the first door. He'll say I'm a thief. Let him. Keep going, both of you. Together. R.A."
- **Call:** "The thief wants to be followed" after the box opens. Outbox slip: "Who do you think R.A. is?"
- **Setup (3 min).**

## Chapter II: Following the trail (7 to 12)

**The trail (runs Days 7 to 11).** Each box holds a trail card from R.A. naming the next stop by a story on the Atlas map (turtle, lamp, sun, "where nobody sinks", snake charmer). The boys agree, write the place on the card and return it in the basket; the next postcard opens "just as you said". A "What we know about R.A." file (Day 7) is pinned on the Incident Board, and each day adds one fact: one day ahead of the Professor; about 1.95 m tall and carries a big old book (matches the Day 5 footprint); knows lamp-ink and has been in the Order since 1979; gives things back; knows the Professor's favourite biscuit. By Day 11 they should be able to guess "an old friend" before the photo confirms it.

### Day 7, Mon 7 Dec: Prague (padlock)
- **Call:** "Arrived in Prague" in the morning. Introduces the trail: R.A. signed the visitors' book yesterday and left a clue only two can read.
- **Trail:** card 1 in the box, "where the turtle got its shell" (Turkey). R.A. file in the basket.
- **Basket:** two postcards from Prague, the first **Atlas envelopes** (airmail C01 with printed labels): Blue gets the Czech note (or €10 if Czech is unconfirmed), Orange gets the Polish 10 złoty. The Order **cipher wheels** (two printed discs each, split pin).
- **Challenge:** assemble the cipher wheel (2 minutes), decode three symbols on the postcard into digits.
- **Box:** location note: "The Engine's first parts are in the cupboard under the stairs" (or wherever Nick picks). Inside: **Engine batch 1** and two blueprint cards.
- **Story:** *Nail Soup* (p82): something made from nothing, by sharing.
- **Setup (5 min).** **Engine blueprints need the marble-run test build first (weekend of 5/6).**

### Day 8, Tue 8 Dec: Istanbul, a catch-up day (padlock)
- **Call:** "What we know" in the morning. A plain recap of the whole case (Stone taken, before and after photos, nothing forced, the print matches nobody, footprint 1.95 m, R.A.'s note, the trail on the Order's first route, one day ahead, R.A. knows the Order) and a simple explanation of the Engine pieces from Day 7.
- **Basket:** postcard each; Atlas envelopes (Turkey 10 lira, Blue; 500,000 lira, Orange: "half a million!"). A captain's log each, two pencils; both cipher wheels from Day 7.
- **Challenge (multi-step, pen and paper):** the Bosphorus ferry log lists passengers, several signed "R.A.". Cross out rows clue by clue using the Incident Board (initials, 1.95 m, one day ahead, carried a big old book); the last row's seat is in Order symbols, decoded with the cipher wheel (KEY on ☀). Blue: six rows, four clues. Orange: four rows, three picture clues.
- **Trail:** postcard confirms Istanbul. R.A. fact: about 1.95 m tall and carries a big old book (Rowan's half of the Atlas, unsaid). Card 2: "follow the lamp" (Arabia).
- **Box:** biscuit card No. 2: "Turkish delight. Not a biscuit. Disqualified." Trail card 2. No Court Figures: they start on Day 9.
- **Story:** *How the Turtle got its Shell* (p19).
- **Setup (3 min).**

### Day 9, Wed 9 Dec: Arabia (padlock)
- **Basket:** postcard; Atlas envelopes (Saudi 5 riyal, Blue; UAE 5 dirhams, Orange). A letter: "Rowan's half of the Atlas was always written in lamp-ink."
- **Trail:** card 3: "where somebody stole the sun" (East Africa). R.A. fact: the UV glow, R.A. since 1979.
- **Call:** "Lamp-ink" when they find the basket (lamp-ink is a Keepers' secret; the Court Figures, explained in China; Blue's photo piece).
- **Challenge:** shine the kit's UV light on their Atlas envelope labels: the digits glow (written in advance with the UV pen). Blue's label also glows "R.A. 1979"; Orange's "R.A. 1980".
- **Box:** **Blue's torn photo piece** (right: a girl's shoulder and hand on an elephant's harness). The first Court Figures: two cream pawns (Blue), two red pawns (Orange), in evidence bags. Not explained until Day 14.
- **Story:** *Leyla and the Lamp* (p11).
- **Setup (2 min).** UV labels are written today, in advance.

### Day 10, Thu 10 Dec: East Africa (padlock)
- **Basket:** postcard; two mirror question cards. Atlas envelopes (Uganda 5000, Blue; 1000, Orange) are held back until the locks open.
- **Challenge (multi-step):** each mirror card asks three questions written backwards; the answers are in their journals and on the board. Blue: passengers on his Day 8 log (6), how many signed R.A. (4), Atlas envelopes before today (3) = 643. Orange: the same with pictures from his log, 4, 3, 3 = 433.
- **Trail:** R.A. fact: gives things back. Card 4: "where nobody sinks" (not on the map; any guess, proved on Day 11).
- **Box:** location note to **the granite mortar** (A11) wrapped in brown paper and tagged "Returned with thanks. R.A.", hidden with **Engine batch 2**.
- **Call:** "My mortar!" after they find it (replaces the Professor's written note; mentions the Engine pieces simply).
- **Story:** *Stealing the Sun* (p94).
- **Setup (3 min).** Check both Day 8 logs are in their journals. The wooden jigsaws arrive today: put them away unseen.

### Day 11, Fri 11 Dec: The float glass (padlock)
- **Call:** "Where nobody sinks" after the box opens: he's at the Dead Sea, the speculoos at his door, more Court Figures, card 5.
- **Trail:** R.A. left the two sea samples and the Professor's favourite biscuit at his hotel door (R.A. fact). Card 5: "where the snake charmer plays, the pink city" (India, Jaipur).
- **Basket:** a letter: "Which sea?" Two "sea water samples" each (glasses labelled A and B; one fresh, one very salty), an egg each, a digit card under each glass.
- **Challenge:** the egg floats in the salty sea (the "Dead Sea"). The code is under that glass. Nick shows the hydrometer (B05) floating higher in the salty glass if it is confirmed.
- **Box:** Court Figures (two each) and biscuit card No. 3.
- **Setup (5 min):** four glasses (two with several spoonfuls of salt stirred in), eggs.

### Day 12, Sat 12 Dec: Jaipur, 1984 (revelation 2, weekend, padlock)
- **Basket:** postcard from Jaipur; Atlas envelopes (India, Blue; Nepal Everest 50, Orange). A sealed envelope marked "For both agents. Open together."
- **Challenge:** the envelope holds **the middle piece**: two young explorers' faces, and on the back "T. & R.A., Jaipur, 1984". With both outer pieces it is complete. The fingerprint on its back matches the lifted print from Day 5.
- **Call:** "Jaipur, 1984" once the photo is complete. The Professor admits who she is, then reads out the box codes: "Blue: three, six, five. Orange: nine, four, seven."
- **Box (padlock, 365 / 947):** the two Outbox slips only. They name Rowan, so they stay hidden until the call.
- **Pin it in the centre of the Incident Board.** Outbox: "The Professor wants to say sorry to Rowan but is stuck. What should his first sentence be?" (tick box: sorry first or hello first)
- **Weekend build:** Engine batches so far, both towers.
- **Story:** *The Snake Charmer* (p51).

## Chapter III: The truth (13 to 18)

### Day 13, Sun 13 Dec: The puzzle egg (weekend)
- **Call:** "A bet about a crocodile" in the morning: Angkor Wat, Cambodia, tonight's story is from here, the skull egg and shared turns.
- **Basket:** postcard from Cambodia; Atlas envelopes (Thailand 20 baht, Blue; Indonesia 2000, Orange). The skull egg (A10) in a box: "Rowan won this from me in 1981. She never gave it back. R.A. has now returned it, which is somehow worse."
- **Challenge:** shared turns (one holds, one steers; swap every 2 minutes; a printed rules card). The rod's tip label: "Still mine. R. 1981". Hints for Nick are on the parent card.
- **Engine batch 3** and building time: its location note is in a sealed envelope, "Do not open until the grey rod is all the way out".
- **Postcard:** the Professor has read their Day 12 Outbox slips (his first sentence to Rowan). Nick quotes each boy's answer in a P.S. on the postcard.
- **Story:** *A Bag Full of Stories* (p123).

### Day 14, Mon 14 Dec: China (padlock)
- **Call:** "The Court Figures" in the morning: China, the chamber with the chequered floor and its two courts of guardians, the wooden pieces.
- **Basket:** postcard from China; Atlas envelopes (China note if confirmed, otherwise Indonesia 10000, Blue; another Indonesia note, Orange). "The Chamber of Two Courts" record card for the Incident Board: guardians from the chamber where the Stone was once kept, sixteen to a court.
- **Challenge (two-step):** the red lens shows three Order symbols, not digits; the cipher wheel turns them into the code. Blue: a second red card hides the new KEY (♥), then ■ ◆ ★ = 526. Orange: his postcard gives KEY on ▲, then ★ ◆ ● = 391.
- **Box:** the rest of both courts (twelve each; Blue cream, Orange red) and **the first jigsaw pieces** ("Rowan's map", two each, unrecognisable). Rowan's red-noise note: "Keep the pieces. They are not where you think."
- **Story:** *The Ivory Wand* (p77).
- **Setup (3 min).** Nick has drawn the house plan on the one shared 12-piece jigsaw by now (after 10 Dec).

### Day 15, Tue 15 Dec: Mexico (padlock)
- **Call:** "Across the Pacific" in the morning: Mexico, the Singing Toad, grown-ups do the iodine.
- **Basket:** postcard; Atlas envelopes (Mexico 20 pesos, Blue; Guatemala 10 quetzales, Orange). Two blank-looking cards. Nick keeps the iodine.
- **Challenge (two-step):** on a tray, an adult dabs iodine on each card: digits written in starch water appear blue-black, each under a picture (toad, cactus, sun) and in the wrong order. Blue works out the order from three clues on his postcard; Orange's postcard shows it in pictures.
- **Box:** jigsaw pieces (two each) and a location note to **Engine batch 4**.
- **Story:** *The Singing Toad* (p45).
- **Setup (5 min).** Test the starch ink on a scrap of the same card first, write the digits and let them dry.

### Day 16, Wed 16 Dec: South America (padlock)
- **Call:** "Bright feathers" in the morning: the mountains of Chile, the birds, one strip per flask.
- **Basket:** postcard; Atlas envelopes (Chile 1000, Blue; Colombia 2000 or Costa Rica 1000, Orange). Three "expedition flasks" each (lemon juice, milk, soapy water in labelled cups) and a colour key card each.
- **Challenge (two-step):** one pH strip per flask; match each strip's colour on the feather key, then Blue solves the sum beside it and Orange counts the bird's tail feathers. Flasks: Blue soap, lemon, milk; Orange milk, soap, lemon.
- **Box:** one jigsaw piece each (the boys then hold 8 of 12; Nick took 2 back on 15 Dec) and biscuit card No. 4.
- **Story:** *How Birds got Bright Feathers* (p28).
- **Setup (5 min).** Use a bar of soap, not washing-up liquid, and test the colours first. Backup if strips run out: the digits are under scratch-off on the key card.

### Day 17, Thu 17 Dec: The parcel opens (revelation 3, padlock)
- **Call (morning):** "The story so far": a plain recap of the case told straight to the boys, then the sums. He promises to ring again tonight.
- **Basket:** a boarding pass each (Chile to Canada) with three sums: gate, row, seat. Blue has two-step word problems (7, 2, 9); Orange has one-step word problems (5, 8, 4).
- **Box:** R.A.'s message only: "Tonight. Together. Bring the parcel to dinner. Don't touch the strings until the telephone rings."
- **Call (dinner):** "Tonight. Together." One string each, break the seal together; he doesn't know what's inside.
- **In the parcel:** Rowan's letter (Blue and Orange each get their own copy), the long key (B06), the photograph of an empty, glowing space.
- **Rowan's letter:** the fiftieth year, the Professor forgot, she chose them, she put their names in the records. "The book has been in your house all along. The Stone is closer than you think."
- **Outbox (after dinner):** "What should we tell the Professor?"

### Day 18, Fri 18 Dec: R.A. speaks (padlock, last school day)
- **Call:** "R.A. speaks", Rowan's first voice. She reads out the codes: "Blue: nine, six, two. Orange: one, five, three."
- **Basket:** postcard from Canada (the Professor has read their Outbox slips; Nick adds a P.S.); Atlas envelopes (Canada $5, Blue; USA $5, Orange); a number slip each.
- **Box:** the **Register of Keepers** page (1926 faded, 1976 Rowan and Thistlewick, 2026 blank for both agents, "Don't sign it yet") and a "Keeper in waiting" card each. No Engine parts (Nick has already given the final batch) and no jigsaw pieces.
- **Register:** pinned on the Incident Board unsigned; both boys sign it on Christmas Eve.
- **Story:** *The Magic Doll* (p112).

## Chapter IV: Coming home (19 to 24)

### Day 19, Sat 19 Dec: Italy, buried treasure (padlock, weekend)
- **Call:** "Not where you think" in the morning: Rome, the chamber floor, he still hasn't dared ring Rowan.
- **Basket:** postcard from Italy; the shared €10 for the Atlas (one label, kept in the Atlas). The printed **chamber floor** (8x8, one shared board, a digit in every square) and a placement card each.
- **Challenge:** Blue's card is a treasure map: three start squares, each with a walk by the compass (B2 to D5, G7 to D3, A4 to F7); the guardian stands where the walk ends, always a pale square. Orange stands a guardian on three pictures (turtle, toad, snake). Lift them: the digit is underneath. "The treasure is never where you think."
- **Box:** one jigsaw piece each (the two Nick took back; 10 of 12 now out), biscuit card No. 5 (Italy) and Rowan's red-noise note: "I borrowed two pieces back. Here they are. Two more to come. R.A." Build both Engine towers to completion.
- **Story:** *Buried Treasure* (p62).

### Day 20, Sun 20 Dec: The Engine runs (padlock)
- **Basket:** a letter each from the Professor and a shared "Keepers' test" rules card. No morning call.
- **Challenge:** build the bridge together, then drop one marble each at the same moment into a labelled catch cup per tower. A disc lies face down in each cup: that agent's code in Order symbols plus the **other** agent's KEY (Blue ▲ ■ ☀, KEY ☾; Orange ● ☀ ✚, KEY ⚓), so they have to tell each other before the cipher wheels work. Backup: scratch-off on the blueprint cards.
- **Call:** "The Engine runs" after the first full run.
- **Box:** a shared certificate, "The Keepers' test is passed", with a line from Rowan ("The last two pieces come tomorrow"), and a "Passed" seal each for their Keeper in waiting cards. No jigsaw pieces.
- **Setup (10 min):** Nick test-runs the Engine with the bridge the night before, then takes the bridge off again.

### Day 21, Mon 21 Dec: Britain (revelation 4)
- **Call:** "Turn again" in the morning: Highgate Hill, London, Dick Whittington; tonight he'll do something brave. It doesn't name the house.
- **Basket:** postcard: "Turn again." The shared £5 for the Atlas. The last two jigsaw pieces, one each.
- **Challenge:** finish the shared jigsaw together: it's **Grandma's house**. The route on the Atlas map loops back to Britain.
- **Incident Board:** the house map replaces the world map.
- **Story:** *Dick Whittington* (p106).

### Day 22, Tue 22 Dec: The Guardian
- **Call:** "We talked for three hours" (he called Rowan).
- **Basket:** LEGO 31145 with a letter: the dragon on the emblem is the Guardian. Shared build with turns (alternate instruction pages).

### Day 23, Wed 23 Dec: To Grandma's
- **Call:** "Safe travels" in the car or on arrival.
- **At Grandma's:** Grandma hands over an envelope, "This came for you two." Inside: Rowan's arrow card (Seeing is not believing; it points the wrong way until seen through a glass of water) and "Tomorrow."
- **Pack:** basket, journals, Atlas, Guardian, jigsaw, long key, the unsigned Register of Keepers, Court Figures, both padlocks, the iPad.

### Day 24, Thu 24 Dec: The Keepers (finale)
See `05-objects-and-mechanics.md` and `03-story.md`. Codes 050 (Blue) and 024 (Orange). After the Stone is lifted, both boys sign the 2026 line of the Register of Keepers (Day 18). Calls: "Final briefing" at the start, "The Keepers" after the Stone is lifted.

---

## Waiting on Nick (blocking)

| Item | Needed by | Blocks |
|---|---|---|
| Corkboard | Day 5 | Incident Board |
| Marble-run test build and photos | Day 7 (do 5/6 Dec) | Engine blueprints, batches |
| Rowan voice ID | Day 18 | Rowan's call |
| House plan drawn on the jigsaw | Day 14 (after 10 Dec) | Jigsaw days |
| UV labels and starch cards written | Days 9, 15 | Two codes |
| Confirm Czech and China notes | Days 7, 14 | Fallback notes are listed |
