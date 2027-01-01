# Codex audio mix: finland-day-fine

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
| mk-2930.wav | City traffic background ambience | Mixkit (Envato) | https://mixkit.co/free-sound-effects/city/ (asset https://assets.mixkit.co/active_storage/sfx/2930/2930-preview.mp3) | Mixkit Sound Effects Free License | city traffic bed | 2026-11-19 |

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

## Uses in this mix

| Recording | Audible action / treatment |
|---|---|
| `assets/sfx/0194.mp3` | Coins land in the payment tray; Recorded small-metal foley for keys going into a pocket |
| `assets/sfx/0303.mp3` | Soft wooden-slide foley for the equal day tabs |
| `assets/sfx/0648.mp3` | Recorded clasp foley as the briefcase opens; Historical case-folder clasp opens; Recorded latch foley for the fastening seatbelt |
| `assets/sfx/1489.mp3` | Soft contact foley as the plain handset is set on the hood; Road-limit marker contacts the demonstration surface; Officer taps the ends of the aligned wooden day tabs |
| `assets/sfx/2118.mp3` | Office room tone behind the income comparison |
| `assets/sfx/2452.mp3` | Tall paper income stack lands on the desk; Shopping brochure closes with a softened contact |
| `assets/sfx/2797.mp3` | Matching ticket forms emerge from the printer; Student receives the short paper slip; Executive receipt unfurls toward the ground; Officer lays both receipts on the office desk; Officer opens and fills the day-fine folder; Identical-price insert slides out of the folder; Student opens the budget envelope; Long receipt drags as the executive sags; Large assessment unfolds for the historical amount; Radar slip is laid beside the case file; Marked income portions slide toward the collection slot; Remaining paper stacks settle in the trays; Receipt folds over the closed brochure; Long receipt catches and is tugged from the door seal |
| `assets/sfx/3024.mp3` | Both drivers make a small shoe scuff as they recoil |
| `films/gta6-cops/audio/sfx-pro/fs-334219.wav` | Student withdraws his hand and winces; Executive leans in to the comparison; Shoe and trousers move away from the accelerator; Executive offers the phone from the parked car |
| `films/gta6-cops/audio/sfx-pro/mk-1436.wav` | Recorded motor foley for the ticket printer |
| `films/gta6-cops/audio/sfx-pro/mk-1564.wav` | Car door closes after the receipt is retrieved |
| `films/gta6-cops/audio/sfx-pro/mk-2930.wav` | Quiet traffic beyond the stationary roadside stop; Distant road traffic; the illustrated cars stay parked |

Exact trims, playback-rate changes, filters, pans and measured voice-relative levels are in `cues-codex.json`. Foley substitutes are described as such; pitching a recorded pop does not synthesise a new tone.

## Build and verification

- 32 hits + 3 beds; 7.85 hits per 10 s.
- 1956800 samples/channel, 48 kHz stereo PCM 24-bit; exactly the voice length.
- BS.1770 integrated loudness -14.011 LUFS; 4x true peak -1.928 dBTP.
- Independent FFmpeg EBU R128: -14.0 LUFS, -1.9 dBTP.
- Master common gain 3.8851 dB; volume + 192 kHz alimiter, automatic gain disabled, latency compensated.
- Voice median speaking reference -20.966 dBFS. Hit levels measure the loudest 400 ms (whole clip if shorter); bed levels measure RMS during speech after ducking. All cue levels precede the common master gain.
- Review method: manual script/word/action-board mapping plus automated source licence, cue density, per-cue level, loudness, true-peak, unchanged-input hash and exact-duration checks. No listening audition, finished-picture sync review or external model review is claimed.

Input SHA-256 at build time:

- `audio/voice.wav`: `ed0b0d63cc1d71f365f464fde826b162fed792f39668a151d9732aa8b60e2d2e`
- `script.json`: `e8587f85e75d1570662f8e80a620aec142c4876889af950d982b8080ab324446`
- `timing.json`: `6c816db210986db7c4898d8eb8b76364201c2a2c16d79ade3d5aea74a2d186ec`
- `review/action-board.md`: `b59f0337de5a2c40f8630b366e51ecf65a816696f77b3a23ec4421ff11cb5b2f`
