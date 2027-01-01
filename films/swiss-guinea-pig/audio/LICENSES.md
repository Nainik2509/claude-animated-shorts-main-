# Codex audio mix: swiss-guinea-pig

Uses only existing recordings in `films/gta6-cops/audio/sfx-pro/` and `assets/sfx/`. No downloads, synthesised tones, music, game audio or copies of raw assets. The voice remains the owner-supplied `voice.wav`.

## Licence lines copied from the local source manifests

Source: `films/gta6-cops/audio/sfx-pro/LICENSES.md`. Its verification date is retained below; no new online licence check is claimed.

- **Freesound CC0** (Creative Commons 0 / public domain dedication, https://creativecommons.org/publicdomain/zero/1.0/): each sound page was fetched and shows only the CC0 licence link. Downloaded file = the page's public high-quality MP3 preview (cdn.freesound.org `-hq.mp3`, ~128 kbps); the original-format download needs a Freesound login, which we do not have.

- **Mixkit Sound Effects Free License** (https://mixkit.co/license/#sfxFree): every item card on the Mixkit category page is tagged with the `sfxFree` licence; Mixkit's licence page describes use "in your commercial and non-commercial projects" with no attribution or payment required (standalone redistribution of the sound files is not allowed, so do not publish this folder). Note: the full licence text opens in a JavaScript modal that could not be fetched statically; re-read it in a browser before any non-video use. File = Mixkit's public preview MP3 (`assets.mixkit.co/active_storage/sfx/<id>/<id>-preview.mp3`).

Original source rows (the original "used for" column describes the GTA6 mix):

| file | title | author | source page | licence | used for | checked |
|---|---|---|---|---|---|---|
| fs-334219.wav | Clothes Rustling 1 | WasabiWielder | https://freesound.org/people/WasabiWielder/sounds/334219/ | CC0 1.0 | cloth rustle | 2026-11-19 |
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

## Uses in this mix

| Recording | Audible action / treatment |
|---|---|
| `assets/sfx/0194.mp3` | Soft small-metal contact foley for the lonely mug toast; Softened mug set-down foley as the friend joins him |
| `assets/sfx/0303.mp3` | Habitat divider slides aside; Human friend slides out the empty chair |
| `assets/sfx/0491.mp3` | Recorded water-bubble foley for the aquarium filter |
| `assets/sfx/0648.mp3` | Carrier latch opens for the second guinea pig; Carrier handle and latch are checked; Introduction-pen carrier latch opens |
| `assets/sfx/1074.mp3` | Cute animal squeak from a pitched soft recorded mouth pop; Companion replies with a different pitched soft pop; New companion gives a cute pitched recorded-pop squeak |
| `assets/sfx/1489.mp3` | Hay scoop gently contacts the unused feeding bowl; Memorial photo frame is placed gently on the shelf; Phone case is handled for the earnest buddy-profile pose |
| `assets/sfx/2118.mp3` | Quiet living-room room tone beside the habitat; Animal-care shop room tone; Gentle home room tone through the loss and care decision; Matching-counter room tone; Home room tone around the matched pair and human friends |
| `assets/sfx/2452.mp3` | Second carrier is set beside the habitat |
| `assets/sfx/2797.mp3` | Owner lifts the social-housing care card; Owner reads and turns the care card; Calendar turns to a later date; Owner opens the companion-service leaflet; Survivor profile card is placed on the matching counter; Candidate profile cards slide beside the survivor photo; Matched paper profiles slide into their sleeve; Paper-friction foley for the care-sheet pencil tick |
| `assets/sfx/3205.mp3` | Aquarium viewing-panel hinge opens; Transport-carrier door opens back at home |
| `films/gta6-cops/audio/sfx-pro/fs-334219.wav` | Soft recorded rustle foley for hay at the empty feeding spot; Quiet hay-chewing and bedding rustle foley; Small paws move through bedding in the alone comparison; Survivor noses the empty hide with soft bedding movement; Two hay portions and bedding shift under the worker hands; Contented pair keep nibbling hay beside the human table |
| `films/gta6-cops/audio/sfx-pro/mk-1898.wav` | Recorded fabric-flutter foley for the birds changing perch |

Exact trims, playback-rate changes, filters, pans and measured voice-relative levels are in `cues-codex.json`. Foley substitutes are described as such; pitching a recorded pop does not synthesise a new tone.

## Build and verification

- 31 hits + 6 beds; 8.29 hits per 10 s.
- 1795200 samples/channel, 48 kHz stereo PCM 24-bit; exactly the voice length.
- BS.1770 integrated loudness -14.007 LUFS; 4x true peak -1.929 dBTP.
- Independent FFmpeg EBU R128: -14.0 LUFS, -1.9 dBTP.
- Master common gain 3.6345 dB; volume + 192 kHz alimiter, automatic gain disabled, latency compensated.
- Voice median speaking reference -20.599 dBFS. Hit levels measure the loudest 400 ms (whole clip if shorter); bed levels measure RMS during speech after ducking. All cue levels precede the common master gain.
- Review method: manual script/word/action-board mapping plus automated source licence, cue density, per-cue level, loudness, true-peak, unchanged-input hash and exact-duration checks. No listening audition, finished-picture sync review or external model review is claimed.

Input SHA-256 at build time:

- `audio/voice.wav`: `88be6dbe43fbc9fee1856947fb81e3483f8ecfe71fed1a9df049d45e12f40ff4`
- `script.json`: `8b5fd062bb62f5eb486ec6994ea64880cf77561b89098bfd6cab163aa9d2d905`
- `timing.json`: `5cd256f69bd2a090bb6f47985adaf3a23114c1456278758679ad1ab2504f12c4`
- `review/action-board.md`: `3fd8b463a24d36f1706106eda70c9ca3aaedca3ad90827cb96f11c0c2fc511ee`
