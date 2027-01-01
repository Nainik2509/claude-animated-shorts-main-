# Script and story analysis v6: competitor vs Sticky Tales

2026-11-16. Private study. Nothing here changes a film file. The rewrite in section 3 is a **suggestion only**: the owner's scripts stay verbatim unless he approves a change.

**Trigger:** the owner rejected `films/forehead-tattoo`. His words: "too slow in the start, script and all not good, nowhere near the competitor".

---

## Top findings

1. **The forehead-tattoo hook takes 7.6 s to deliver one idea.** That is 16 caption words at 2.1 words/s. Most of the delay is the "$150,000" spoken at the end, which alone takes 2.1 s. The competitor's city-gates reel delivers a question, the viewer's objection and a reversal ("actually, the opposite is true") in 6.8 s.
   - First 8 s: 20 spoken words for us, against 29 and 33 in the two reels.
   - Syllable rate in the first 8 s: 4.3/s for us, against 5.1 and 5.5/s.
2. **44% of the forehead-tattoo narration repeats or teases instead of adding a fact.** The competitor reels spend 3-7% on this.
   - Line 2 ("And the station actually let them do it") adds nothing.
   - Line 3 rewinds with "Back in 2000" and spends 8.4 s re-explaining the deal from the hook.
   - "They got the tattoos" was already said in the hook.
   - "And the most ridiculous part?" is a teaser.
   - The last line restates the hook. The original film's ending matches the "too slow / not good" verdict.
3. **The spine that recurs across the 22 competitor samples is: an odd act or paradox, then doubters, then rising obstacles, then "You see," then an ironic payoff.** The fiction shorts and the two explainer reels vary it.
   - The main question stays open until **55-85%** of the runtime (median about 70%).
   - Obstacles arrive every few seconds before that.
   - About 12 of 20 shorts have someone mocking or opposing the hero.
   - About 14 of 20 have short in-character lines (2-6 words).
   - Forehead-tattoo has no doubter, no dialogue and no "why".
4. **Their endings always add something new.**
   - Competitor endings, counted over 20 shorts: comeuppance of the mockers (6), a twist that recasts the story (5), a one-line mechanism punchline (7), an ironic in-world label (1), the last of the levels (1).
   - At least 7 of 20 end on a word that echoes the first line.
   - None ends with a question for comments, a moral or a summary.
   - Ours: 2 of 8 end with a comment request (School Bus, Wallet), 2 with a moral (Speed, Delhi), 3 with a summary or restatement (Panda, Gift, Forehead). Only Onoda ends on a real callback.
5. **Our scores on the 12-point rubric (section 2) follow the owner's own ranking.**
   - Onoda 20/24, Wallet 17, Gift 14, Speed 13, School Bus 11, Delhi 11, Panda 9, Forehead-tattoo 7.
   - Onoda already follows the formula: paradox hook at 2.5 s, four reversals, 96% new information, a callback ending ("one order").
   - Speed beats its score through topic pull (a trending celebrity plus an emotional quote), not through structure.
6. **Their visuals carry part of the writing.** The jokes and numbers live on props in the world: a war-years counter that flips to a peace counter, a sin price list, a "nothing" room labelled as a career-development room, a pill's spa sign, an "on paper nobody gambled" sign. We write lines like "took the offer seriously" or "the most ridiculous part?", which have nothing to show.
7. **Runtime follows the number of beats.**
   - Competitor shorts run 31-78 s (median about 60 s, per `references/STYLE_BIBLE.md`), and the reels 86 s and 162 s. They feel faster than our 33-53 s films because nearly every sentence adds something.
   - Our accepted target stays 20-25 s for most stories (production memory, 8 Nov analytics). Write 8-12 real beats and let the runtime follow.

---

## 0. Data and method

| Source | What was done | Files |
|---|---|---|
| `reel_1.mp4` (86.1 s), `reel_2.mp4` (161.9 s) | Copied to `films/analysis-v6/src-script/`. Audio extracted with ffmpeg and transcribed with faster-whisper `small.en` (`local_files_only`, word timestamps) under `-I` | `films/analysis-v6/script-data/reel_{1,2}-transcript.txt`, `reel_{1,2}-words.json` |
| `references/sheets/short01..20_sheet.jpg` | 60 frames per short, sampled across the whole short, with one burned-in caption word per frame. The visible words were read in order and the beat skeleton rebuilt. | Table 1a |
| Our 8 scripts | `script-original.txt` plus each film's `timing.json` (word times from the delivered voice) | `script-data/metrics.py`, `syll.py` |

**Metrics**
- **Words per second:** caption tokens divided by duration. A spoken-word version expands numbers ("$150,000" counts as 5 words).
- **Syllables per second:** estimated by vowel groups.
- **Filler share:** the share of speech time in sentences that only repeat (R) or tease/summarise/moralise (F). The rest are new-fact sentences (N).
- **First turn:** the first "but / until / actually / yet" reversal.

**Caveats**
- The sheets show only about 60 of each short's roughly 200 words, so section 1a is an inferred skeleton, not a transcript.
- The two reels are long build-up explainers. They are not the same format as the 20 story shorts.
- Performance also depends on topic, voice and visuals, and the sample is small: 8 of our films, and the owner's notes on 4 of them.

---

## 1. The competitor's script formula

### 1a. Reconstructed skeletons (paraphrased)

| # | Story | Hook type | Rivals and obstacles | Reveal at (frame/60) | Ending |
|---|---|---|---|---|---|
| 01 | Ship's cook pours "soup" (oil) into the sea before a storm | Absurd act | Crew laughs, captain grabs him, storm, pirates mock and board | Soup-bowl analogy at f41 (68%) | Giant wave lands on the mocking pirates |
| 02 | Man bets his life savings on the slowest horse (a milk-cart horse at 100-1) | Absurd act with stakes | Regulars laugh; a buddy on the hill signals the result | "you see" at f43 (72%) | Wins by a nose; nobody is laughing any more (callback) |
| 03 | Town built in rings around a guarded button (fiction) | Mystery object | Guards, rules, a glow dimming yearly, 47 scratches | Late | Twist at the button |
| 04 | Fastest gunslinger never draws first and still wins | Paradox | Duels; "how is that possible?" | "Think of catching your falling phone" at f40 (67%) | Your body reacts before you decide |
| 05 | Shop that buys memories (fiction) | Odd premise | Rent, hospital, selling whole summers | Late | Cured brother asks about their pet frog; he sold that memory |
| 06 | Two identical scratch cards: he can tell which one wins | Paradox / ability claim | Got fired, buys stacks, spreads them across the apartment | Mechanism at f31 (52%) | Tells the lottery; the game is pulled within a week |
| 07 | "Safety bell" graves; a bell rings at night | Odd fact | "You go." "No, you check."; the wife sits listening | "you see" at f55 (92%) | He faked his death to dodge debts; she lets him stay buried; the house is hers |
| 08 | Cashier says a $1M ticket lost and keeps it | Bad act | Daydream boat named after "finders keepers"; long wait at the claims office | "you see" at f46 (77%) | The customer was an undercover sting |
| 09 | Japan almost never fires people, so companies use an empty room | Paradox, then "Imagine you..." | No work, ignored, desk removed | Law explained at f50 (83%) | Ironic door label: career-development room |
| 10 | Burglar breaks in only to move a couch one inch | Absurd act | Furniture keeps moving; police laugh; dad loses his mind | "you see" at f53 (88%) | The cheap buyer of the house is the burglar |
| 11 | Inventor's bronze dragon jar; the court laughs | Invention plus mockery | "It's a toy", banished, guards mock his warning | Mechanism after the payoff (f46) | Palace in rubble; a pendulum sensed a distant quake |
| 12 | Levels of cannonballs | Second-person, counter-intuitive | 5 levels; pirates vs Navy ("not to be outdone") | Each level | One shot through a warship |
| 13 | Knight buys a pardon for a crime he hasn't committed yet | Absurd request | Price list for sins, queues, priest charges extra | Context early | Knight robs the priest, already forgiven |
| 14 | One smith sells a spear that pierces anything and a shield nothing pierces, to two warring kings | Paradox | 100 years of war; armies stare for a week; both kings secretly ask "which is real?" | f51 | Both are plain iron; nobody dares test; war counter flips to peace |
| 15 | How do painkillers find the pain? | Question, "you" | The pill's journey; road signs inside the body | "Picture your body as a house" at f26 (45%) | Every alarm is silenced; you only notice the one in your head |
| 16 | Gambling is illegal in Japan, yet pachinko is everywhere | Paradox | Thousands of players; police walk past; no cash payouts | "you see" at f51 (85%) | A separate window buys the tokens; on paper nobody gambled |
| 17 | Your slot reel stops one click short | Second person | Switch machines; a buddy says "it's warming up"; $100 in | "Crack it open" at f33-36 (58%) | Near-misses are weighted far above the jackpot |
| 18 | Scientist drops people off a tower to test "time slows down" | Absurd act | Wrist display flashing numbers too fast to read | Result at f37-46, explanation at f48 (80%) | The brain records more detail, so the replay feels slow |
| 19 | Can a human fake random numbers? | Challenge | Fake cheques; elevator buttons analogy; coin streaks | f14 and f31 | Fakes avoid streaks, so they always look fake |
| 20 | How to nap holding steel balls and wake up a genius | Absurd instruction, "you" | Steps, then "here's the weird part" | Sleep-stage explanation at f38-44 (65%) | Wakes holding the idea; ends on "balls" (callback) |
| R1 | Why did city gates open inward? | Question, then voiced objection; reversal at 5.4 s | 5 reasons, each cause then effect | Throughout | Fixed closer: congratulations, you've understood it |
| R2 | Build the island fortress | Second-person build | 9 problem-then-fix steps | Throughout | Fixed closer: you built it, plus 3 short facts |

**Hook types (22):**

| Hook type | Count |
|---|---|
| Absurd or odd act by a person, or an absurd instruction | 9 |
| Paradox stated as fact ("X, yet Y") | 5 |
| Question with a non-obvious answer | 3 |
| Second-person scenario | 3 |
| Fiction mystery | 2 |
| Topic-first opener ("China has a cute way...") | 0 |

### 1b. Measured numbers

| | Competitor | Ours (range; forehead-tattoo) |
|---|---|---|
| Hook length | R1: 12 words, 3.2 s. Style bible: 10-16 words | 8-20 words, 2.3-7.6 s; **FT: 16 tokens, 7.6 s** |
| Words/s overall | 3.31, 3.44 (reels); 3.5-4.1, median 3.7 (20 shorts, style bible) | 2.19-3.20; FT 2.95 (hook **2.11**) |
| Syllables/s (estimate) | 5.0-5.3 | 4.0-4.9; FT 4.8 |
| First 8 s | 29-33 spoken words, 2-3 beats | 20-26 words; **FT 1 beat** |
| First reversal | 5.4 s (6%), about 12 s (7%); sheets: mockery or obstacle in the first ~10% | Onoda 2.5 s · Gift 3.9 s · Speed 7.5 s · Delhi 10.6 s · Panda 12.2 s · Wallet 19.0 s · School none · **FT 27.2 s (66%)** |
| Filler share (repeat/tease/moral) | 7% (R1), about 3% (R2) | Onoda 4 · Wallet 8 · Delhi 21 · Gift 21 · School 22 · Panda 29 · **FT 44** · Speed 46 (%) |
| Pauses over 0.25 s | about 1.1 s per 10 s (reels) | 0.25-2.1 s per 10 s; FT 0.25. FT is not slow because of pauses. |
| Sentence length, median | 16 and 13 words (reels) | 6-12 |
| Doubter or dialogue | About 12 of 20 / about 14 of 20 | 1 of 8 has a direct quote (Speed) |
| Main reveal position | 55-85% (median about 70%) | Onoda 87% · FT 66% (but nothing new after it) |
| Ending | 0 comment requests, 0 morals; at least 7 of 20 echo line 1 | 2 comment requests, 2 morals, 3 restatements, 1 callback |
| Length | 31-78 s (median about 60); reels 86 and 162 s | 33-53 s |

### 1c. The formula as rules

**R1. The frame-0 hook is the strangest true action or paradox, in 12 words or fewer and 4 s or less.**
- It must be showable as one image.
- Best types: a person doing something absurd ("bet everything on the slowest horse", "moved a couch one inch", "pardon for a crime not yet committed"), or a paradox ("illegal, yet everywhere"; "never draws first, always wins").
- No year, name or backstory in line 1.
- Never open on the topic ("X has a cute way of...", "Presidents receive gifts...").

**R2. Line 2 opens the gap.** Use one of these:
- the viewer's objection (R1 asks "wouldn't that make them weaker?" and answers "actually, the opposite");
- the mockers (the crew laughs, the court laughs);
- a deadpan button.

The viewer should know what they are waiting for by about 5 s.

**R3. After the hook, move only forward.** One jump to the start of the story is fine. Never rewind and re-explain what the hook already said ("Back in...", "Rewind to...").

**R4. Every sentence adds a new fact, action or reversal.** Keep repeats, teasers and summaries to 10% of the words or less (competitor 3-7%). Signposts only work when the next line really surprises ("here's the weird part" in short 20 leads straight into the nap trick).

**R5. Build a ladder.** Put the first obstacle in the first 15% of the runtime. After that, a new obstacle or bigger stakes every 5-8 s, with at least 3 rising beats. Rivals carry the stakes: pirates vs Navy ("not to be outdone"), two kings, the priest vs the knight.

**R6. Keep one big open loop and close every loop.** Hold the why/how/what-happens question until 55-85% of the runtime. Never open a loop you cannot close. Forehead-tattoo opens "they took the station to court" and never says what happened.

**R7. Use short in-character lines (2-6 words), deadpan.** Examples: a doubter's "making soup?", the cashier's "Sorry, not a winner", the townsfolk's "You go." "No, you check." Use at most about 3 per film. For true stories, only paraphrase reported facts.

**R8. Put the mechanism late, after the stakes peak.** Introduce it with "You see," (14 of 20 per the style bible) or "Picture..." / "Think about...", followed by an everyday second-person analogy (catching a falling phone, the body as a house of smoke alarms).

**R9. End with a new twist or a callback, in 12 words or fewer, and land on the punchline word.**
- Good endings: the mockers get theirs, the story is recast, or a one-line mechanism punch.
- Echo the first line where possible ("nobody's laughing any more", the war counter flipping to peace).
- No comment request, no moral, no summary.

**R10. Write for the eye.**
- Every line names something you can show.
- Plan in-world labels that carry numbers and jokes (counters, price lists, door signs, receipts).
- Say a number once and show it as a label.

**R11. Pace.**
- 3.3-3.7 words/s; the hook at 3 words/s or more.
- No dead air.
- Long numbers only in the hook when the number is the hook.

**R12. Humour comes from deadpan situations, not exclamation marks or CAPS.** Devices that work:
- claim vs reality (a fancy name that just means "garbage");
- rule of three (cookies, chocolate, shampoo);
- ironic labels;
- the mockers proved wrong.

**R13. Follow one character, present tense.** Use a named everyman or "you". Facts arrive as things happening to him, not as a list. Even the explainers (15, 16, 17, 20) cast "you" or a pill as the hero.

**R14. Length = number of beats × about 3 s.** Do not pad to reach a length. For us: 8-12 beats gives 25-40 s.

---

## 2. Scorecard of our scripts

Each rule is scored 0 (missed), 1 (partly) or 2 (met).

Rule key:
- **H** hook (R1)
- **T** premise and first turn within 15% (R2, R5)
- **NR** no rewind (R3)
- **NF** at least 85% new information (R4)
- **E** at least 3 rising beats (R5)
- **D** doubter, rival or dialogue (R7)
- **L** loop held and closed (R6)
- **M** mechanism or reveal (R8)
- **EN** ending (R9)
- **P** character point of view (R13)
- **V** visual writing (R10)
- **S** pace: 2 = at least 3.3 w/s overall and a hook of at least 3 w/s; 1 = at least 2.8 w/s; 0 = otherwise, or a hook under 2.5 w/s

| Script | Dur | w/s | Filler | 1st turn | H | T | NR | NF | E | D | L | M | EN | P | V | S | **/24** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Onoda | 39.8 | 2.71 | 4% | 2.5 s | 2 | 2 | 1 | 2 | 2 | 1 | 2 | 2 | 2 | 2 | 2 | 0 | **20** |
| Wallet Road | 37.5 | 3.20 | 8% | 19.0 s | 2 | 1 | 2 | 2 | 1 | 1 | 1 | 2 | 1 | 1 | 2 | 1 | **17** |
| Gift Auction | 33.4 | 3.11 | 21% | 3.9 s | 0 | 2 | 2 | 1 | 1 | 1 | 1 | 2 | 1 | 0 | 2 | 1 | **14** |
| Speed Indonesia | 52.5 | 2.74 | 46% | 7.5 s | 1 | 2 | 0 | 0 | 1 | 2 | 2 | 1 | 0 | 2 | 2 | 0 | **13** |
| School Bus | 43.3 | 2.89 | 22% | none | 1 | 1 | 2 | 1 | 1 | 0 | 0 | 2 | 0 | 0 | 2 | 1 | **11** |
| Delhi Air | 47.7 | 2.77 | 21% | 10.6 s | 1 | 1 | 1 | 1 | 1 | 0 | 2 | 2 | 0 | 0 | 2 | 0 | **11** |
| Panda Diplomacy | 34.7 | 2.19 | 29% | 12.2 s | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 2 | 0 | **9** |
| **Forehead Tattoo** | 41.3 | 2.95 | **44%** | **27.2 s** | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | **7** |

The ranking agrees with the owner's notes: Onoda and Speed did better than School Bus and Panda, and Forehead-tattoo was rejected. The production memory also records that the best retention came from "He did X, with a twist" stories (Wallet 74.7%, Dog 73.1%).

**Per script: the biggest problem and the fix**

- **Onoda (20).** The model to copy.
  - Paradox hook (1945 ended, but one soldier kept fighting for 29 years), then forward in time.
  - Obstacles in a ladder: leaflets, family messages, comrades die.
  - A condition twist ("unless his commander...") and a callback ending ("one order").
  - Missing: a doubter line and pace (2.7 w/s).
- **Wallet Road (17).** Strong second-person hook and a punchline twist ("that's why he's in jail").
  - The law lines are 23-24 words each (the two clauses together run 46 words).
  - First turn at 51%.
  - Ends with a comment request. Cut it; the jail punchline is the ending.
- **Gift Auction (14).** Topic-first hook ("Presidents receive gifts...").
  - Better hook: open on the act. For example, a gift to India's Prime Minister goes on the auction block and anyone can bid; this uses facts already in his script.
  - "But India does something different" is a teaser.
  - The contrast closer is neat but restates.
- **Speed (13).** Teasers ("surprised everyone", "there's a reason"), a rewind ("Rewind to September 2024"), two restatements and a moral: 46% filler.
  - What worked: the topic pull, a held "why Indonesian?" loop, and a real quote as the emotional payoff.
- **School Bus (11).** The question gives the answer away ("why yellow?", then "the winner: yellow"), so the loop is empty.
  - No character, a sad emotional line, and a comment request at the end.
  - Fix: open on the professor and his 50 colour swatches, have experts argue (a doubter), reveal a non-obvious fact (peripheral vision), and end on the extra second.
- **Delhi Air (11).** A 20-word conditional question as the hook (6.4 s), an argument with no character, and a lecturing ending.
  - Fix: follow one person on Diwali night and the morning after, and end on the image of the lid over the city.
- **Panda (9).** Topic-first, no person, 6.0 s of pauses (2.19 w/s), "here's the catch" plus a summary plus a quip that restates the hook.
- **Forehead Tattoo (7).** See section 3.

---

## 3. Forehead Tattoo: diagnosis and SUGGESTED rewrite

### 3a. Line-by-line diagnosis of the delivered script

| Time | Line (owner's) | Label | Problem |
|---|---|---|---|
| 0.0-7.6 | Hook: two men, logo, forehead, promised $150,000 | N | Right hook type but double the length: 16 tokens; the number alone takes 2.1 s at the end |
| 8.4-10.5 | "And the station actually let them do it." | R | Vague reaction; no new fact; nothing to show |
| 10.8-19.2 | "Back in 2000... $30,000 a year for five years." | R (minor N) | Rewind; repeats the hook's deal for 8.4 s. Only the year, "a DJ" and the payment split are new |
| 19.4-22.2 | Names, "took the offer seriously" | N (minor) | The heroes appear at 19 s (47%) |
| 22.4-23.2 | "They got the tattoos." | R | Already in the hook |
| 23.5-26.9 | Lawsuit says the station even paid for them | N | The best escalation detail, but delivered flat |
| 27.2-31.3 | Station says it was a joke | N (turn) | The only reversal, at 66% |
| 31.5-33.1 | "So they took the station to court." | N | Opens a loop that is never closed |
| 33.3-34.5 | "And the most ridiculous part?" | F | Teaser for something that is not new |
| 34.8-39.9 | Left with permanent ads for a company that never paid | R | The hook's irony restated; no twist, no callback word |

Result:
- 5 new-fact sentences out of 10.
- 17.7 of 39.9 s of speech (44%) repeats or teases.
- No doubter, no dialogue, no showable joke and no ending twist.

### 3b. SUGGESTION, not approved. Rewrite at about 33-36 s (about 110 spoken words)

> **Status: SUGGESTION FOR THE OWNER. Do not voice or produce without his explicit approval.**
>
> It keeps every fact in his script, adds no new factual claims and does not name the real station. As in the film, use our own "93" badge.

| # | Beat | Narration | Est. time* | Show it (in-world label) |
|---|---|---|---|---|
| 1 | HOOK | Two men tattooed a radio station's logo on their foreheads. | 0.0-3.2 | Frame 0: two men side by side in tattoo chairs; push in to the same badge on both foreheads |
| 2 | Gap (deadpan) | On purpose. | 3.2-3.8 | Both give a deadpan thumbs-up |
| 3 | Setup (one jump back, then forward only) | It's 2000. A DJ makes an offer on air: | 3.8-7.3 | Whip to a radio studio; ON AIR lamp snaps on; wall calendar "2000" |
| 4 | Stakes | "Tattoo our logo on your forehead, and we'll pay you $30,000 a year. For five years." | 7.3-13.0 | DJ at the mic; payout board flips "$30,000 / YEAR × 5" |
| 5 | Objection (plants the joke) | $150,000 for a forehead? Sounds like a joke. | 13.0-17.1 | Board total "$150,000"; the DJ smirks at the producer through the glass |
| 6 | Heroes commit | David Winkelman and his stepson take it seriously. | 17.1-19.7 | Kitchen radio; the two men look at each other and nod |
| 7 | Rule-of-three joke | Not a sticker. Not the arm. The forehead. | 19.7-22.2 | Three quick inserts: sticker sheet, arm, forehead plus needle; order slip "PLACEMENT: FOREHEAD" |
| 8 | Escalation and lawsuit seed | According to their lawsuit, someone from the station even paid for the ink. | 22.2-26.3 | An envelope with the station badge slides across the tattoo counter; receipt marked "PAID" |
| 9 | Go to collect | Then they go to collect. | 26.3-27.9 | Station lobby; the two present an invoice "$150,000 DUE" |
| 10 | TURN (joke #2) | And the station says... it was all a joke. | 27.9-31.2 | The receptionist laughs; the invoice drops into a desk tray labelled "JOKES" |
| 11 | Reframe (new) | The station got two walking billboards. | 31.2-32.7 | The two walk under an empty roadside billboard ("YOUR AD HERE"), then match-cut to their foreheads |
| 12 | Payoff and loop (joke #3) | And the joke? It's on their foreheads. | 32.7-35 | Back to the frame-0 framing of both foreheads, so the video loops into line 1 |

\*Estimated at 3.15 spoken words/s, the rate the owner's ElevenLabs take achieved on the current film. At the competitor's 3.4 w/s it runs about 32 s.

**Why this version should hold better (estimated, same rubric)**

| Measure | Delivered | Rewrite |
|---|---|---|
| Hook | 7.6 s | About 3.8 s |
| Beats in the first 8 s | 1 | 3 (act, deadpan gap, the offer) |
| Rewinds | 1 | 0 |
| Filler share | 44% | Under 10% (only "On purpose" and the rule-of-three joke re-use the hook) |
| Main reversal | At 66%, with nothing new after it | At about 80%, followed by a new reframe and the callback |
| Open loops | The court case is never resolved | No unresolved loop. The lawsuit is planted at about 22 s and explained by the turn at about 28 s. |
| Doubter | None | The viewer's objection (line 5) |
| Running joke | None | "Joke" three times: viewer's objection, station's claim, punchline |
| Last word | Not an echo | Echoes line 1 |
| Rubric score | 7 | About 19-20 |

**Fact check (all from the owner's script):**
- Two men, the station's logo, foreheads, permanent.
- 2000; a DJ's offer of $30,000 a year for five years, so $150,000.
- David Winkelman and his stepson took it seriously.
- Per their lawsuit, someone from the station paid for the tattoos.
- When they went to collect, the station claimed it was all a joke.
- They were left with the tattoos and never paid.

**Rhetorical, not factual claims:** "On purpose", "Sounds like a joke", "Not a sticker. Not the arm", "two walking billboards".

**To verify before voicing:**
- "On air" is implied by "a DJ announced". Confirm the offer was broadcast.
- If the men later removed the tattoos, change line 12 to "It was tattooed on their foreheads."
- If the owner has a reliable source for the lawsuit's outcome, add one line of 10 words or fewer after line 10. Otherwise leave the verdict out, as above.

**Alternatives the owner can pick from**
- **Hook B (second person):** "Would you tattoo a radio logo on your forehead for $150,000? Two men did." About 4.5 s. Then cut the "$150,000" from line 5, which becomes "Sounds like a joke, right?"
- **Ending B (his contrast style, as in Gift Auction):** "For the station, it was a joke. For them, it's permanent."
- **Trim to about 30 s:** drop line 7 (the joke beat) and line 3's "It's 2000" (show the year on the calendar instead).

**Production notes, not part of the script:**
- Keep the owner's ElevenLabs voice and target 3.3-3.4 w/s.
- Place "STICKY TALES" on the stepson's shirt (brandShirt) and on the tattoo-parlour poster (brandSign) during lines 6-8, which is the middle third.
- The visual column needs no overlay text beyond the existing number and caption rules: every label is on a prop.

---

## 4. Pre-production script checklist (one page; apply before any voice take)

**HOOK (0-4 s)**
- [ ] Line 1 is the strangest true act or a paradox, 12 words or fewer and 4 s or less spoken, showable as one image on frame 0.
- [ ] No year, name, backstory or definition in line 1. Not topic-first.
- [ ] Line 2 opens the gap: the viewer's objection, the mockers, or a deadpan button. The viewer knows what they are waiting for by 5 s.
- [ ] Read-aloud test: the first 8 s carry at least 2 beats and at least 25 spoken words.

**SPINE**
- [ ] Forward in time after the hook. At most one jump to the start. No "Back in..." or "Rewind to..." that re-explains the hook.
- [ ] Label every sentence N (new fact/action/turn), R (repeat) or F (teaser/summary/moral). R plus F is 10% of words or less.
- [ ] First obstacle or turn by 15% of the runtime. After that, a new obstacle or bigger stakes every 5-8 s; at least 3 rising beats.
- [ ] A doubter, rival or mocker, or a voiced objection. In-character lines of 2-6 words, 3 at most, paraphrasing facts only.
- [ ] One main open loop held to 55-85% of the runtime. Every loop opened is closed (verdicts, "why", "what happened").
- [ ] If there is a mechanism: "You see," or "Picture...", plus an everyday second-person analogy, after the stakes peak.
- [ ] We follow one person (a named everyman or "you") in present tense. Facts arrive as things happening to him.

**ENDING (last 1-2 lines)**
- [ ] It adds something new: a twist, the mockers getting theirs, a recast of the story, or a mechanism punchline. 12 words or fewer.
- [ ] The last word is the punchline and ideally echoes line 1, so the video loops.
- [ ] No comment request, no moral, no summary, no "the most X part?" teaser.

**VISUAL WRITING**
- [ ] A SHOW column for every line, with one concrete object or action. Delete lines with nothing to show.
- [ ] At least 3 in-world labels carry numbers or jokes (counters, signs, receipts, price boards). Say each number once.
- [ ] STICKY TALES placements planned: a shirt plus a sign, one of them in the middle third.

**PACE, LENGTH, TRUTH**
- [ ] Words = target seconds × 3.3. For example 25 s is about 85 words and 35 s about 115 words. Runtime follows beats; never pad.
- [ ] Median sentence 8-14 words, none over 25. Hook delivered at 3 w/s or more. No dead air.
- [ ] Every claim traces to the owner's script or a cited source. Unverified items are flagged. The owner's script stays verbatim unless he approves edits.
- [ ] Score it with the section 2 rubric. **Ship at 18/24 or above.** Below that, fix the lowest rows first: H, NF, EN.

---

## Files

- `films/analysis-v6/script-report.md`: this report.
- `films/analysis-v6/script-data/`: reel transcripts (text and word-level JSON) and the analysis scripts (`transcribe.py`, `metrics.py`, `syll.py`).
- `films/analysis-v6/src-script/reel_{1,2}.mp4`: untrusted copies of the competitor reels, about 70 MB, for private study. **They are not git-ignored. Exclude or delete them before the next commit.**
