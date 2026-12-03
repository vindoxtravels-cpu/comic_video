# Character bible: Study in Germany

The original cast for the approved 22-scene plan (`scenes/scenes.json`), drawn to `reference/style-guide.md`. No character, outfit or branding is taken from the reference video.

- **See everyone together:** `characters/reference-sheet.svg`
- **See one character's faces:** `characters/<id>/sheet.svg` (6 expressions, 6 mouths)
- **Rebuild everything:** `python3 scripts/build_characters.py`. Edit the `CAST` table there, not the SVGs, because the script overwrites them.

## Cast at a glance

| Name | Role | Height | Silhouette | Skin | Hair | Outfit | Accessories | Scenes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Kavi** | Lead, lip-syncs the Narrator | 760 px | Square shoulders; widest at hoodie hem; curly cloud adds height | `#C68A5E` | Black curly cloud | Mustard hoodie `#F2B33D`, grey trousers, blue sneakers | Round glasses | 1–14, 16–22 |
| **Mira** | Friend, the student going to Germany | 690 px | Compact and rounded; round head inside a helmet-shaped bob | `#8D5A3B` | Near-black bob, blue clip | Cream tee, seafoam dungarees, orange shoes | Orange crossbody bag | 2–22 |
| **Otto** | Elder: bank officer, visa officer | 700 px | Pear-shaped, wide hips; tall head; big white beard | `#F0C8A8` | Bald, grey tufts, full beard | Clay cardigan over cream shirt, brown trousers | Blue bow tie, walking stick | 12–13 |
| **Lena** | Crowd: tall student | 860 px | Tallest and thinnest; long coat | `#F5D3B8` + freckles | Auburn ponytail, side fringe | Green belted coat, slate trousers, brown boots | Orange striped scarf | 7–9, 17–19, 22 |
| **Sami** | Crowd: young teen | 540 px | Shortest; biggest head-to-body ratio | `#5E3A26` | Short curls under cap | Blue striped tee, grey shorts, red sneakers | Orange cap, yellow backpack | 7–8, 17–19, 22 |
| **Noor** | Crowd: student | 720 px | Soft A-line; rounded headscarf outline | `#D9A27A` | Plum headscarf | Teal knee-length tunic, stone trousers | Yellow tote with a book | 7–9, 17–19 |
| **Tomas** | Crowd: student | 790 px | Broadest; wide head and shoulders | `#E2B48F` | Brown beard and sideburns | Red check flannel, blue jeans, brown boots | Green beanie with pompom, headphones | 7–8, 17–19, 22 |
| **Priya** | Crowd: student | 740 px | Slim top, flared midi skirt; high bun | `#A86B47` | Black high bun, gold band | Lilac blouse, plum skirt, clay sandals | Gold hoops, camera on a strap | 7–9, 17–19, 22 |

Heights are in pixels on the 1920×1080 stage, measured from the feet to the top of the head without hair. Every character has a different skin tone, hair shape and main outfit colour, so each one can be told apart in a crowd.

## Personality and acting notes

| Character | Personality | Acting |
| --- | --- | --- |
| **Kavi** | Warm, upbeat guide | Talks with both hands: points at cards, waves, counts steps on fingers. Default face: happy. Sings every line, so the mouth follows the vocal. |
| **Mira** | Curious, a little nervous at first, grows confident | Reacts more than talks. Arc: confused in scenes 2–4, thinking in 5 and 11, happy from the chorus on. |
| **Otto** | Kind, precise, slow to smile | Stamps forms and peers over the counter. Neutral face; happy only when the visa is approved in scene 13. |
| **Lena** | Calm, friendly local | Gives directions and cheers in the chorus. |
| **Sami** | Energetic | Jumps on the beat and is always first to wave. |
| **Noor** | Organised | Carries books, nods along and claps. |
| **Tomas** | Laid-back | Big gestures; sings the loudest in the night-market chorus. |
| **Priya** | Points things out to the others | Takes photos of everything: raises the camera on chorus hits. |

## Files for each character (`characters/<id>/`)

Every file is an SVG on the same 600×1000 canvas, with the feet on y = 960 and the body centred on x = 300. The parts line up when stacked, so there is no positioning to do.

| File | What it is |
| --- | --- |
| `shadow.svg` | Ground ellipse (ink at 18%) |
| `accessory-back.svg` | Things behind the body (Sami's backpack) |
| `hair-back.svg` | Hair or scarf behind the head (bob, ponytail, headscarf drape, bun) |
| `body.svg` | Neck, torso and outfit details, legs, feet |
| `head.svg` | Head shape, ears, nose (freckles for Lena) |
| `expressions/<name>.svg` | Eyes, brows and cheeks. Six of them: `neutral`, `happy`, `confused`, `thinking`, `shouting`, `disagreeing` |
| `mouths/<name>.svg` | Six mouth shapes, listed in the next section |
| `hair.svg` | Front hair, hats, beard |
| `accessory-head.svg` | Glasses (Kavi), earrings (Priya) |
| `accessory-body.svg` | Bags, scarf, bow tie and cane, headphones, camera, backpack straps |
| `arm-left.svg`, `arm-right.svg` | One arm each (left and right as the viewer sees them), with a mitten hand, hanging at 9°. Rotate around the shoulder pivot. |
| `character.svg` | Every layer put together in the default pose |
| `sheet.svg` | Face sheet: the expressions in the top row, the mouths in the bottom row |
| `rig.json` | Layer order, pivots, hand points, mouth centre, defaults |

**Layer order (back to front):** shadow, accessory-back, hair-back, body, head, expression, mouth, hair, accessory-head, accessory-body, arm-left, arm-right.

**Moving parts:**
- **Head:** `hair-back`, `head`, `expression`, `mouth`, `hair` and `accessory-head` all turn together around `pivots.head`, the base of the neck.
- **Arms:** each turns around its own shoulder pivot.
- **Whole character:** scale or bob around `pivots.body`, the point on the floor between the feet.

### Mouth shapes (lip-sync)

| File | Use for |
| --- | --- |
| `rest` | M, B, P and silence |
| `smile` | Closed smile; resting happy |
| `ee` | E, I, S, T, D, N, K, G, Y |
| `aa` | A, H, loud or held sung vowels |
| `oo` | O, U, W, Q |
| `ff` | F, V |

The song only gives word timings, not individual speech sounds. Lip-sync can cycle `aa`, `ee` and `oo` while a word is sung, use `ff` for words that start with F or V, and drop to `rest` in gaps longer than 0.25 s.

### Expression pairings used on the sheets

| Expression | Mouth |
| --- | --- |
| neutral | rest |
| happy | smile |
| confused | oo |
| thinking | rest |
| shouting | aa |
| disagreeing | ff |

## Style rules these drawings follow

- Outlines are 4 px ink `#2B2433` on bodies and 2.5 px on inner details, with rounded joins.
- Heads are rounded squares; Mira and Sami are rounder. Heads take up 29–40% of total height.
- Eyes are vertical white ovals with ink pupils, and the eyes keep the same shape in every expression. Emotion comes from the brows, pupils, lids and cheeks.
- Limbs are outlined capsules with no visible joints. Hands are 3-finger mittens.
- Colours come from the style-guide tokens, plus per-character skin and outfit colours.
