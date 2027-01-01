# Codex audio mix: singapore-gum

Uses only existing recordings in `films/gta6-cops/audio/sfx-pro/` and `assets/sfx/`. No downloads, synthesised tones, music, game audio or copies of raw assets. The voice remains the owner-supplied `voice.wav`.

## Licence lines copied from the local source manifests

Source: `films/gta6-cops/audio/sfx-pro/LICENSES.md`. Its verification date is retained below; no new online licence check is claimed.

- **Freesound CC0** (Creative Commons 0 / public domain dedication, https://creativecommons.org/publicdomain/zero/1.0/): each sound page was fetched and shows only the CC0 licence link. Downloaded file = the page's public high-quality MP3 preview (cdn.freesound.org `-hq.mp3`, ~128 kbps); the original-format download needs a Freesound login, which we do not have.

- **Mixkit Sound Effects Free License** (https://mixkit.co/license/#sfxFree): every item card on the Mixkit category page is tagged with the `sfxFree` licence; Mixkit's licence page describes use "in your commercial and non-commercial projects" with no attribution or payment required (standalone redistribution of the sound files is not allowed, so do not publish this folder). Note: the full licence text opens in a JavaScript modal that could not be fetched statically; re-read it in a browser before any non-video use. File = Mixkit's public preview MP3 (`assets.mixkit.co/active_storage/sfx/<id>/<id>-preview.mp3`).

Original source rows (the original "used for" column describes the GTA6 mix):

| file | title | author | source page | licence | used for | checked |
|---|---|---|---|---|---|---|
| fs-334219.wav | Clothes Rustling 1 | WasabiWielder | https://freesound.org/people/WasabiWielder/sounds/334219/ | CC0 1.0 | cloth rustle | 2026-11-19 |
| mk-1436.wav | Camera auto focus | Mixkit (Envato) | https://mixkit.co/free-sound-effects/camera/ (asset https://assets.mixkit.co/active_storage/sfx/1436/1436-preview.mp3) | Mixkit Sound Effects Free License | CCTV servo/zoom whirr | 2026-11-19 |
| mk-1564.wav | Car door slam | Mixkit (Envato) | https://mixkit.co/free-sound-effects/car/ (asset https://assets.mixkit.co/active_storage/sfx/1564/1564-preview.mp3) | Mixkit Sound Effects Free License | car door | 2026-11-19 |
| mk-1898.wav | Cloth slide out | Mixkit (Envato) | https://mixkit.co/free-sound-effects/clothes/ (asset https://assets.mixkit.co/active_storage/sfx/1898/1898-preview.mp3) | Mixkit Sound Effects Free License | outfit swish | 2026-11-19 |

Source: `assets/sfx/LICENSE.txt` (verbatim relevant lines):

> Source: BigSoundBank.com by Joseph Sardin. Licence page: https://bigsoundbank.com/licenses.html
> Released under CC0 1.0, WTFPL or a Public Domain Dedication. Commercial use allowed, no attribution required.
> Sounds marked Free and Royalty Free are not registered in Content ID. If a claim appears, dispute it citing the licence page and the sound number.
> Optional credit: Additional sounds: Joseph SARDIN - BigSoundBank.com
> Used in loyal-dog and dark-forest: 0097 0112 0128 0137 0218 0232 0572 0682 0705 0873 0904 1060 1103 1301 1405 1544 1798 1880 1930 2452 2460 2461 2857 3205 3459 (each page checked 2026-11-07).
> Added for instagram (each page checked 2026-11-07): 0194 0236 0448 0462 1074 1734 1742 1796 2363 2531 2969
> Added for east-india (each page checked 2026-11-08): 1482 1483 1489 1633 1685 1808 2314 2338 2402 2728 2797 3024 3263
> Added for pringles and bitcoin (each page checked 2026-11-08): 0187 0229 0491 0579 0648 1305 1417 1430 1523 1588 1590 1670 2086 2371 2573 2672 3577
> Added for wallet-road (each page checked 2026-11-13, CC0): 0303 0608 1713 2358 2359
> Added for forehead-tattoo (each page checked 2026-11-16, CC0): 0490 2118 2679
> Added for chenab-bridge (each page checked 2026-11-18, CC0): 0120 high-speed train passage, 0277 train horn, 0900 train passing slowly, 0952 short welds

## Uses in this mix

| Recording | Audible action / treatment |
|---|---|
| `assets/sfx/0194.mp3` | Coin taps the counter |
| `assets/sfx/0303.mp3` | Foley drawer slide as the empty gum drawer shuts; Medical-gum drawer slides into view |
| `assets/sfx/0648.mp3` | Slowed recorded suction-pop foley for sticky gum; Sticky elevator button releases with suction-pop foley; Medical-gum drawer latch releases; Recorded lid-latch foley for the bin closing |
| `assets/sfx/0900.mp3` | Recorded slow train passage as carriage rail ambience; Rail movement fades as the carriage stops |
| `assets/sfx/1489.mp3` | Cleaner sets the sealed sample tray on the counter |
| `assets/sfx/2118.mp3` | Quiet shop fixture and room hum; Quiet transit-lobby electrical room tone; Shop and neighbouring pharmacy room tone |
| `assets/sfx/2358.mp3` | Softened metal rattle as the gum shutter lowers |
| `assets/sfx/2797.mp3` | Counter history card turns to 1992; Long cleanup invoice unrolls below the counter; Pharmacist presents the medical-gum compartments; Second gum pack is lifted and handled; Paper-friction foley for the pen writing the ledger entry; Pharmacist finishes and settles the ledger page; Pharmacist folds the dispensing bag top; Wrapper crinkles as the hero intercepts the gum |
| `assets/sfx/3024.mp3` | Customer takes the last step to the counter |
| `assets/sfx/3205.mp3` | Recorded hinge foley for the sticky mailbox flap |
| `films/gta6-cops/audio/sfx-pro/fs-334219.wav` | Soft recorded rustle foley for lifting a plain pack; Customer reaches toward the snack bag |
| `films/gta6-cops/audio/sfx-pro/mk-1436.wav` | Recorded servo foley for the sliding train doors; Door motor strains briefly at the blocked edge |
| `films/gta6-cops/audio/sfx-pro/mk-1564.wav` | Softened recorded latch foley for the closing sales shutter; Stock hatch latches in front of the incoming carton |
| `films/gta6-cops/audio/sfx-pro/mk-1898.wav` | Recorded sliding-friction foley for the retail carton; Customer turns toward the friend at the table |

Exact trims, playback-rate changes, filters, pans and measured voice-relative levels are in `cues-codex.json`. Foley substitutes are described as such; pitching a recorded pop does not synthesise a new tone.

## Build and verification

- 28 hits + 4 beds; 7.17 hits per 10 s.
- 1873600 samples/channel, 48 kHz stereo PCM 24-bit; exactly the voice length.
- BS.1770 integrated loudness -14.007 LUFS; 4x true peak -1.927 dBTP.
- Independent FFmpeg EBU R128: -14.0 LUFS, -1.9 dBTP.
- Master common gain 3.1720 dB; volume + 192 kHz alimiter, automatic gain disabled, latency compensated.
- Voice median speaking reference -20.192 dBFS. Hit levels measure the loudest 400 ms (whole clip if shorter); bed levels measure RMS during speech after ducking. All cue levels precede the common master gain.
- Review method: manual script/word/action-board mapping plus automated source licence, cue density, per-cue level, loudness, true-peak, unchanged-input hash and exact-duration checks. No listening audition, finished-picture sync review or external model review is claimed.

Input SHA-256 at build time:

- `audio/voice.wav`: `7a64d353e3a013199c1af0ad276b5190e91b7e3799fa9cd351e9cc9dcefa7884`
- `script.json`: `a41d95b9e01b1650a8755c049fb98587aa9256951e92475aa42abd5774582e38`
- `timing.json`: `a6e3a315528f257247eb36a98a492c3ba356e8a188007210c3108cc8cf1c9699`
- `review/action-board.md`: `c8a8df3783bb958dc88abbe13caebd0668764a7e8b19650ff5276e174772db02`

## Earlier mix provenance (preserved)

# Singapore Gum: licensed sound sources (audio/sfx)

Checked 2026-11-20. Real recordings only: no synthesised sounds, no music, no recognisable transit-system chimes (the door chime is a generic ascending 3-tone triad). Nothing reused from films/gta6-cops/audio/sfx-pro (none of its car/siren/HUD sounds fit this film). Raw downloads live in `sfx/download/` (untrusted; audio only, never executed); `sfx/<id>.wav` is the same file converted to 48 kHz PCM with ffmpeg. Only files used by `build_mix.py` are kept. Do not publish/redistribute this folder.

## Licences

- **Freesound CC0** (https://creativecommons.org/publicdomain/zero/1.0/): each sound page was fetched and shows the CC0 licence link. File = the page's public high-quality MP3 preview (cdn.freesound.org `-hq.mp3`).
- **Mixkit Sound Effects Free License** (https://mixkit.co/license/#sfxFree): free for commercial and non-commercial projects, no attribution required; standalone redistribution of the files is not allowed. File = Mixkit's public preview MP3 (`assets.mixkit.co/active_storage/sfx/<id>/<id>-preview.mp3`), id found on the listed category page.

## Files

| file | title | author | source page | licence | used for | checked |
|---|---|---|---|---|---|---|
| fs-335364.wav | roller shutter | nicola_ariutti | https://freesound.org/people/nicola_ariutti/sounds/335364/ | CC0 1.0 | shutter down | 2026-11-20 |
| fs-563265.wav | coin  push on table | cupido-1 | https://freesound.org/people/cupido-1/sounds/563265/ | CC0 1.0 | coin tap | 2026-11-20 |
| fs-705390.wav | Air Brake Applied | chungus43A | https://freesound.org/people/chungus43A/sounds/705390/ | CC0 1.0 | train stop | 2026-11-20 |
| fs-383804.wav | Metal Mailbox Opening and Closing | deleted_user_7146007 | https://freesound.org/people/deleted_user_7146007/sounds/383804/ | CC0 1.0 | mail flap | 2026-11-20 |
| fs-689125.wav | Footsteps shoe.wav | Pelouta | https://freesound.org/people/Pelouta/sounds/689125/ | CC0 1.0 | step | 2026-11-20 |
| fs-344432.wav | Cardboard Box Slides and Rustling | GrayJoy | https://freesound.org/people/GrayJoy/sounds/344432/ | CC0 1.0 | carton slide | 2026-11-20 |
| fs-269338.wav | Candy Wrapper Crinkle | BluetoothBoy | https://freesound.org/people/BluetoothBoy/sounds/269338/ | CC0 1.0 | wrapper crinkle | 2026-11-20 |
| mk-1837.wav | Refrigerator hum | Mixkit (Envato) | https://mixkit.co/free-sound-effects/hum/ (asset https://assets.mixkit.co/active_storage/sfx/1837/1837-preview.mp3) | Mixkit Sound Effects Free License | shop bed (fridge hum room tone) | 2026-11-20 |
| mk-1639.wav | Train station depart ambience | Mixkit (Envato) | https://mixkit.co/free-sound-effects/train/ (asset https://assets.mixkit.co/active_storage/sfx/1639/1639-preview.mp3) | Mixkit Sound Effects Free License | metro/train bed | 2026-11-20 |
| mk-3199.wav | Cinematic room tone loop | Mixkit (Envato) | https://mixkit.co/free-sound-effects/room/ (asset https://assets.mixkit.co/active_storage/sfx/3199/3199-preview.mp3) | Mixkit Sound Effects Free License | lobby bed | 2026-11-20 |
| mk-1907.wav | Heavy drawer close | Mixkit (Envato) | https://mixkit.co/free-sound-effects/drawer/ (asset https://assets.mixkit.co/active_storage/sfx/1907/1907-preview.mp3) | Mixkit Sound Effects Free License | drawer shut | 2026-11-20 |
| mk-1104.wav | Page turn single | Mixkit (Envato) | https://mixkit.co/free-sound-effects/paper/ (asset https://assets.mixkit.co/active_storage/sfx/1104/1104-preview.mp3) | Mixkit Sound Effects Free License | card flip | 2026-11-20 |
| mk-3204.wav | Plastic hit | Mixkit (Envato) | https://mixkit.co/free-sound-effects/plastic/ (asset https://assets.mixkit.co/active_storage/sfx/3204/3204-preview.mp3) | Mixkit Sound Effects Free License | tray set down | 2026-11-20 |
| mk-324.wav | Juicy insect fast squish | Mixkit (Envato) | https://mixkit.co/free-sound-effects/squish/ (asset https://assets.mixkit.co/active_storage/sfx/324/324-preview.mp3) | Mixkit Sound Effects Free License | gum stick squish | 2026-11-20 |
| mk-224.wav | Elegant door announcement | Mixkit (Envato) | https://mixkit.co/free-sound-effects/bell/ (asset https://assets.mixkit.co/active_storage/sfx/224/224-preview.mp3) | Mixkit Sound Effects Free License | generic 3-tone door chime | 2026-11-20 |
| mk-1638.wav | Train door close | Mixkit (Envato) | https://mixkit.co/free-sound-effects/train/ (asset https://assets.mixkit.co/active_storage/sfx/1638/1638-preview.mp3) | Mixkit Sound Effects Free License | doors close (motor) + doors jam (bump, low-passed) | 2026-11-20 |
| mk-1637.wav | Train door open | Mixkit (Envato) | https://mixkit.co/free-sound-effects/train/ (asset https://assets.mixkit.co/active_storage/sfx/1637/1637-preview.mp3) | Mixkit Sound Effects Free License | doors reopen | 2026-11-20 |
| mk-1117.wav | Classic click | Mixkit (Envato) | https://mixkit.co/free-sound-effects/click/ (asset https://assets.mixkit.co/active_storage/sfx/1117/1117-preview.mp3) | Mixkit Sound Effects Free License | button press | 2026-11-20 |
| mk-3102.wav | Duct tape bandage | Mixkit (Envato) | https://mixkit.co/free-sound-effects/paper/ (asset https://assets.mixkit.co/active_storage/sfx/3102/3102-preview.mp3) | Mixkit Sound Effects Free License | sticky peel | 2026-11-20 |
| mk-3100.wav | Medical bandage package open | Mixkit (Envato) | https://mixkit.co/free-sound-effects/package/ (asset https://assets.mixkit.co/active_storage/sfx/3100/3100-preview.mp3) | Mixkit Sound Effects Free License | envelope peel | 2026-11-20 |
| mk-2383.wav | Paper scroll in an office | Mixkit (Envato) | https://mixkit.co/free-sound-effects/office/ (asset https://assets.mixkit.co/active_storage/sfx/2383/2383-preview.mp3) | Mixkit Sound Effects Free License | invoice unroll | 2026-11-20 |
| mk-2854.wav | Quick lock sound | Mixkit (Envato) | https://mixkit.co/free-sound-effects/lock/ (asset https://assets.mixkit.co/active_storage/sfx/2854/2854-preview.mp3) | Mixkit Sound Effects Free License | shutter latch | 2026-11-20 |
| mk-2857.wav | Gear fast lock tap | Mixkit (Envato) | https://mixkit.co/free-sound-effects/lock/ (asset https://assets.mixkit.co/active_storage/sfx/2857/2857-preview.mp3) | Mixkit Sound Effects Free License | drawer latch | 2026-11-20 |
| mk-1906.wav | Old drawer opening | Mixkit (Envato) | https://mixkit.co/free-sound-effects/drawer/ (asset https://assets.mixkit.co/active_storage/sfx/1906/1906-preview.mp3) | Mixkit Sound Effects Free License | drawer open | 2026-11-20 |
| mk-2385.wav | Paper crinkle | Mixkit (Envato) | https://mixkit.co/free-sound-effects/office/ (asset https://assets.mixkit.co/active_storage/sfx/2385/2385-preview.mp3) | Mixkit Sound Effects Free License | pack rustle | 2026-11-20 |
| mk-2370.wav | Fast signing with a pen | Mixkit (Envato) | https://mixkit.co/free-sound-effects/office/ (asset https://assets.mixkit.co/active_storage/sfx/2370/2370-preview.mp3) | Mixkit Sound Effects Free License | pen scratch | 2026-11-20 |
| mk-2858.wav | Gear metallic lock sound | Mixkit (Envato) | https://mixkit.co/free-sound-effects/lock/ (asset https://assets.mixkit.co/active_storage/sfx/2858/2858-preview.mp3) | Mixkit Sound Effects Free License | hatch latch | 2026-11-20 |
| mk-2996.wav | Quick paper crumple sound | Mixkit (Envato) | https://mixkit.co/free-sound-effects/office/ (asset https://assets.mixkit.co/active_storage/sfx/2996/2996-preview.mp3) | Mixkit Sound Effects Free License | bag fold | 2026-11-20 |
| mk-486.wav | Plastic CD cover close hard | Mixkit (Envato) | https://mixkit.co/free-sound-effects/plastic/ (asset https://assets.mixkit.co/active_storage/sfx/486/486-preview.mp3) | Mixkit Sound Effects Free License | bin lid | 2026-11-20 |

Speech check (faster-whisper small.en) on every bed and on the chime/door files: room tones and the train-station bed gave no transcript or only noise hallucinations ("...", "T", "you"); the chime and door clips gave typical whisper hallucinations on tonal/short non-speech ("This is the end of this video", "Thanks for watching") and contain no voices. Freesound metro-interior recordings (with announcements) and Mixkit 1634 "Train waiting at station" were not used.
