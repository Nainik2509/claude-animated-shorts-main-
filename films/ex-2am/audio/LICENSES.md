# Codex audio mix: ex-2am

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
> Added for simulation (page checked 2026-11-09): 0502
> Added for wallet-road (each page checked 2026-11-13, CC0): 0303 0608 1713 2358 2359
> Added for forehead-tattoo (each page checked 2026-11-16, CC0): 0490 2118 2679

## Uses in this mix

| Recording | Audible action / treatment |
|---|---|
| `assets/sfx/0303.mp3` | Mattress creaks as he tucks his knee toward the screen; Teaching-model PAUSE lever strains mechanically; Recorded spring-creak foley as the model brake slackens; Phone-token carriage rolls farther along the teaching model; Bed creaks as the hero sits with relaxed shoulders |
| `assets/sfx/0502.mp3` | Recorded lab machinery hum behind the small-study scanner |
| `assets/sfx/0648.mp3` | Mechanical pull engages on the CRAVE side of the model; PAUSE lever releases after the tray is relocated |
| `assets/sfx/1489.mp3` | Soft fingertip-on-phone-case contact; SEND is not pressed; Quiet pencil contact as the researcher indicates the comparison; Phone is set face-down on the wooden bedside surface; Softened phone-case contact as it is caught against the blanket; Softened wooden-wheel foley as the phone token creeps; Phone rests on the living-room charging stand; Roommate fingers touch the nearby phone case; Hero retrieves his own phone from the hall-side ledge; Both phone cases settle on the wooden charging ledge |
| `assets/sfx/1734.mp3` | One short softened recorded typing gesture |
| `assets/sfx/1742.mp3` | One softened recorded finger-tap foley for MUTE; One softened recorded finger-tap foley for deleting the contact |
| `assets/sfx/2118.mp3` | Quiet bedroom lamp and room hum; Bedroom room tone through the tired reach-and-catch; Quiet lab teaching-bench room tone; Connected bedroom, living room and hallway room tone |
| `assets/sfx/2797.mp3` | Sticky note presses onto the bedside mirror; Self-blaming sticky note peels off; Illustrated brain book opens; Researcher exchanges the picture presentation card; Comparison reference sheet is set beside the display; Discarded sticky note falls into the bin |
| `assets/sfx/3024.mp3` | Hero gets up and walks through the visible doorway |
| `assets/sfx/3205.mp3` | Door eases shut after both phones are placed outside |
| `films/gta6-cops/audio/sfx-pro/fs-334219.wav` | Bedsheet shifts beneath the tired hero; Sleeve settles when the thumb stops short of sending; Participant clothes move against the scanner bed; Sleeve rustles as his hand returns toward the phone; Roommate bedding shifts in the second bedroom; Phone and pillow exchange with the tired friend |
| `films/gta6-cops/audio/sfx-pro/mk-1436.wav` | Recorded motor foley for the scanner bed |
| `films/gta6-cops/audio/sfx-pro/mk-1898.wav` | Participant makes a small involuntary reach toward the image; Blanket shifts beneath the drooping shoulders; Recorded sliding-friction foley as the landing tray moves away; Soft pillow pat as the hero offers it from the doorway |

Exact trims, playback-rate changes, filters, pans and measured voice-relative levels are in `cues-codex.json`. Foley substitutes are described as such; pitching a recorded pop does not synthesise a new tone.

## Build and verification

- 38 hits + 5 beds; 8.92 hits per 10 s.
- 2044800 samples/channel, 48 kHz stereo PCM 24-bit; exactly the voice length.
- BS.1770 integrated loudness -13.998 LUFS; 4x true peak -1.930 dBTP.
- Independent FFmpeg EBU R128: -14.0 LUFS, -1.9 dBTP.
- Master common gain 3.7365 dB; volume + 192 kHz alimiter, automatic gain disabled, latency compensated.
- Voice median speaking reference -20.844 dBFS. Hit levels measure the loudest 400 ms (whole clip if shorter); bed levels measure RMS during speech after ducking. All cue levels precede the common master gain.
- Review method: manual script/word/action-board mapping plus automated source licence, cue density, per-cue level, loudness, true-peak, unchanged-input hash and exact-duration checks. No listening audition, finished-picture sync review or external model review is claimed.

Input SHA-256 at build time:

- `audio/voice.wav`: `f3703ce40d42119924451567b02feb1e7586b2983bbaa3350308d78897e376fa`
- `script.json`: `9048520b07d43c0f4f2295536aff4fe024db2609eb182f78d2ccbefc510209a7`
- `timing.json`: `cecccb2ff15e82c7a0f23bafc21f75c818d60494d2359d0ae4cfd6557c6dcdeb`
- `review/action-board.md`: `abcde56247283b07f47de18715b406ca3b1dd5cc0763ab89d820708f01e4eef3`
