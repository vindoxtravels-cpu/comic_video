# Style guide

The rules for our own 1920×1080, 30 fps explainer videos. They are based on the visual *grammar* of the reference video, not its look.

- **Source studied:** `Song/Reference/5cc9b727d4b94caebe04bb0135bb731e.MOV` (2 min 13 s, 1920×1088). There are 44 stills in `reference/frames/`, one every 3 seconds.
- **Originality rule:** the reference has its own characters, a channel watermark and series branding. We use none of them. Each section below gives "What the reference does" only as analysis. "Our design" is what we build: new characters, a new palette, new card branding and no watermark copied from anywhere.

---

## 1. Colour palette

### What the reference does (analysis only)

The reference uses flat fills with no gradients on characters. Daytime scenes are warm and low-saturation: cream, sand and sage. Interiors use one strong wall colour, for example deep teal against terracotta. Night scenes are navy with warm yellow window lights. Accent text is mustard. Each scene gets one saturated accent.

Measured from frames:

| Where | Sampled hex |
| --- | --- |
| Day sky | `#DFE6DE` |
| Day pavement and walls | `#E8DDC0`, `#EAE3D0` |
| Road | `#818275` |
| Trees | `#87A177` |
| Café wall | `#347473` |
| Café upper wall | `#C28A5F` |
| Night sky | `#1C1F37`, `#242644` |
| Night windows | `#E2CF9C`, `#F8DE9E` |
| Card fill | `#FAF6EA` |
| Card top bar (day) | `#8F2F3D` |
| Card headline (day) | `#C59026` |

### Our design

We keep the same *structure*: a muted base, one accent per scene, and a separate day set and night set. All the hues are new.

**Ink and neutrals**

| Token | Hex | Use |
| --- | --- | --- |
| `ink` | `#2B2433` | All outlines, body text |
| `paper` | `#FFF9F0` | Card fill (day) |
| `mist` | `#EDE7F2` | Day sky |
| `stone` | `#D9D2C7` | Pavement, floors |
| `asphalt` | `#6E6A78` | Roads |
| `lane` | `#F4F1EA` | Road markings |

**Day scene set**

| Token | Hex | Use |
| --- | --- | --- |
| `apricot` | `#F2B48C` | Building A |
| `lilac` | `#C8B6E2` | Building B |
| `seafoam` | `#A8D8C8` | Building C |
| `leaf` | `#6FA86A` | Trees, plants |
| `leaf-dark` | `#4E8550` | Tree shadow side |
| `sun` | `#FFD36E` | Sun, highlights |

**Interior set**

| Token | Hex | Use |
| --- | --- | --- |
| `plum-wall` | `#5B3B6E` | Main wall |
| `clay` | `#D9825B` | Upper wall, counters |
| `wood` | `#8A5A3C` | Furniture |

**Night set**

| Token | Hex | Use |
| --- | --- | --- |
| `night-1` | `#161A2E` | Sky top |
| `night-2` | `#262B4A` | Sky low, far buildings |
| `night-3` | `#3A3F63` | Near buildings |
| `glow` | `#FFC94D` | Windows, lamps |
| `neon-pink` | `#FF5FA2` | Signs (sparingly) |
| `neon-cyan` | `#4FE3E0` | Signs (sparingly) |

**Brand and cards**

| Token | Hex | Use |
| --- | --- | --- |
| `brand` | `#2F6FDE` | Card top bar (day), progress |
| `brand-warm` | `#FF8A3D` | Card top bar (night), highlights |
| `headline` | `#E0662B` | Card headline (day) |
| `headline-night` | `#FFC94D` | Card headline (night) |
| `muted` | `#7C7486` | Secondary card text |
| `card-night` | `#1E2240` | Card fill (night) |

Rules:
- Each scene uses at most **one** saturated accent outside the cards.
- No gradients on characters or props. Gradients only on skies and lamp light cones, and only at 30–40% opacity.
- Body text contrast must be at least 4.5:1 against the card fill.

---

## 2. Outline thickness

### What the reference does

There is one dark outline on everything: characters, props and buildings. At 1080p it is about 3 px on characters and about 2–3 px on background buildings. Small details such as buttons, eye pupils and the mouth line are drawn without outlines or with very thin lines. Corners are rounded.

### Our design

| Element | Stroke at 1080p | Colour |
| --- | --- | --- |
| Characters (body, head, limbs) | **4 px** | `ink` |
| Inner details (mouth, brows, hands) | 2.5 px | `ink` |
| Foreground props | 3 px | `ink` |
| Mid-ground buildings | 2 px | `ink` at 70% |
| Far background | **no outline** | n/a |

- Use `stroke-linejoin: round` and `stroke-linecap: round` everywhere.
- Let the outline thickness tell the viewer how near a layer is: thick near, none far. This is the main way the picture reads as layered.

---

## 3. Character proportions

### What the reference does

The figures are puppet-style cut-out rigs:
- **Head:** about 30% of total height, with oversized round white eyes and a small mouth.
- **Body:** a short, boxy torso.
- **Limbs:** thin stick limbs joined by visible round pivots at shoulder, elbow and hip, so the figures move like jointed paper puppets.
- **Feet:** small rounded shoes.
- **Shadow:** a soft dark ellipse on the floor under the feet.
- **Crowds:** extras are the same rig, recoloured and slightly smaller.

### Our design (original cast)

We keep the *idea* of a simple jointed rig and change the shapes and silhouettes.

| Part | Spec, for a lead about 760 px tall |
| --- | --- |
| Head | **Rounded square** (corner radius 35%), 34% of height (about 260 px), slightly wider than tall |
| Eyes | Vertical ovals 44×56 px, white with an `ink` pupil 18 px. Eyes sit on the head's midline. |
| Brows | Thick 8 px rounded bars. Brows carry most of the emotion. |
| Torso | Trapezoid, wider at the hips, 28% of height |
| Arms and legs | Tapered capsules 22 px wide (not sticks). Joints are hidden inside, so there are no visible pivot circles. |
| Hands | 3-finger mitten shapes, 40 px |
| Feet | Flat ovals 60×24 px |
| Ground shadow | Ellipse at 120% of shoulder width, `ink` at 18% opacity |

**Cast** (all new; none resemble the reference figures)

| Role | Look |
| --- | --- |
| **Lead** | Curly hair cloud in `ink`, round glasses, mustard `#F2B33D` hoodie, `asphalt` trousers, `brand` sneakers |
| **Friend** | Short bob with a side clip, `seafoam` dungarees over a `paper` tee |
| **Elder** | Bald with a grey beard, `clay` cardigan, walking stick |
| **Crowd extras** | The same rigs at 85% scale, shirts recoloured from the scene accent list, with simplified faces (eyes only) |

Rules:
- The lead always stands at the horizontal centre or on the right third. The left third is kept clear for the text card.
- Keep a library of expressions: neutral, happy, confused, thinking, shouting and disagreeing. Each is a brow-and-mouth swap; the eyes keep their shape.
- Idle motion is a 2 px vertical bob every 1 s and a blink every 3–4 s.

---

## 4. Text card design

### What the reference does

There is one rounded card in the **top-left corner**, about 700×420 px with a corner radius of about 24 px and a soft drop shadow. A thick coloured bar sits across its top edge. Text is centred in up to three lines:
1. The word in the target script (large, accent colour)
2. A romanised reading (bold, dark)
3. The English meaning (grey)

At night the card turns dark navy and the bar turns gold. Words that have been taught come back later in faded form, as a reminder. A small page counter, such as `4/20`, appears in the corner.

### Our design

| Property | Value |
| --- | --- |
| Position | Top-left, x=56 y=64 |
| Size | 640×360 px; height grows with content |
| Corner radius | 28 px |
| Fill | `paper` (day) or `card-night` (night) |
| Top bar | **Pill-shaped tab inside the card**, 120×10 px, at top-left 32 px in (not a full-width rule), coloured `brand` or `brand-warm` |
| Shadow | 0 12 px 28 px `ink` at 18% |
| Border | 2 px `ink` at 10% |

Line styles:

| Line | Size and weight | Colour |
| --- | --- | --- |
| Line 1, target word | 84 px, weight 800 | `headline` or `headline-night` |
| Line 2, reading | 40 px, weight 700 | `ink`, or `paper` at night |
| Line 3, meaning | 32 px, weight 500 | `muted` |
| Counter | 22 px, bottom-right, as `03 / 20` | `muted` |

- **Fonts:** Noto Sans Kannada for the script line and Inter for the Latin lines. Both are free (OFL).
- **Animation in:** the card slides from x−40 px with opacity 0→1 over 10 frames, ease-out. Then the lines stagger in, 4 frames apart.
- **Animation out:** fade over 6 frames.
- **Contrast pairs** (for example *know ↔ don't know*): show both words side by side with an arrow ⇄ between them. The old word dims to 35%.
- **Recap mode:** an earlier word is shown at 35% for 1 s and then snaps to full when it is used again.

---

## 5. Speech bubble style

### What the reference does

The reference uses small white rounded-rectangle bubbles with a dark outline and a short tail, placed right next to the speaker's head. Each holds one short word in bold dark text. A tiny tag sometimes labels a prop. Floating script letters in circles drift around a character for "learning" moments, and "?" marks fly out for confusion.

### Our design

**Bubbles**
- Shape: a **cloud-edged ellipse**, a scalloped outline with 6–8 lobes.
- Fill `paper`, 3 px `ink` stroke.
- The tail is two small circles leading toward the mouth, a thought-chain style used for speech too. This is our signature.
- Text: 34 px, weight 800, `ink`, never more than 3 words.
- Pop-in: scale 0.6→1.08→1 over 8 frames, with the tail circles appearing 2 frames after.

**Prop tags:** small `brand` pills with white 22 px text, pinned with a 2 px line to the object.

**Effects**

| Moment | Effect |
| --- | --- |
| Confusion | 3–5 `brand-warm` "?" glyphs spiral upward and fade over 24 frames |
| Learning | Script letters in `sun` circles orbit the head once, then pop away |
| Idea | A `sun` starburst (8 rays) next to the head, 12 frames |

---

## 6. Background layers

### What the reference does

The reference is built from flat 2D layers, in front-to-back order:
1. Floor or pavement strip with small decorative floor motifs
2. Road with dashed lane
3. Row of pastel buildings or an interior wall with props (counter, menu board, shelves, plants)
4. Trees
5. Sky with a few clouds and a sun

Night versions swap to a skyline with lit windows, string lights and neon signs. Light cones fall from ceiling lamps indoors.

Locations rotate through a street, a café, a metro platform, a crossing and a night festival street.

### Our design

Build every location from these named layers, as separate components in `backgrounds/`:

| Layer | Content | Parallax factor |
| --- | --- | --- |
| L0 `sky` | Flat colour + 2–3 soft clouds or stars | 0.1 |
| L1 `far` | Skyline silhouettes, no outline, 1 tone darker than sky | 0.25 |
| L2 `mid` | Buildings, shopfronts and walls, 2 px outline, windows as rounded rects | 0.5 |
| L3 `near` | Trees, poles, signboards, 3 px outline | 0.8 |
| L4 `ground` | Road and pavement, starting at y=860 | 1.0 |
| L5 `actors` | Characters and their shadows; feet at y≈1010 | 1.0 |
| L6 `fx` | Bubbles, particles, light cones | 1.0 |
| L7 `ui` | Text card, counter, optional small logo of our own | Fixed |

**Our own location set:** a canal-side street with pastel row houses, a juice bar interior (plum wall, clay counter, fruit crates), a bus stop with a route board, a rooftop at dusk, and a night market with lantern strings in `glow`.

Rules:
- Background detail stays at least 30% less saturated than the characters, so the actors always pop.
- Floor decoration is our own motif: small `brand` dot-triplets spaced 240 px apart.

---

## 7. Camera behaviour

### What the reference does

The camera is mostly **locked off** in a wide shot with the character centred. Occasionally there is a slow push-in on a detail, such as moving closer to a menu board. In cut-ins the character is framed from mid-shot up. There is no handheld shake. Scenes with several characters re-centre slightly to keep the group framed.

### Our design

| Move | Spec |
| --- | --- |
| Default | Locked wide shot, scale 1.0 |
| Breathing | Imperceptible scale 1.00→1.02 over each 4–6 s beat, so static shots never freeze |
| Push-in | To 1.25×, over 20 frames, ease-in-out, centred on the subject. Use for emphasis words. |
| Pan | Horizontal only, 200–400 px over 30 frames. Use the parallax factors above, so near layers move more. |
| Punch | Scale 1.0→1.06→1.0 over 6 frames on the beat of a key word or musical hit |

Rules:
- Keep everything within a 60 px safe margin; the card stays fixed, outside the camera group.
- Limit moves to one per beat: never pan and push at the same time.

---

## 8. Transitions

### What the reference does

Judging from the stills, which only show one moment every 3 s:
- Scene changes are hard cuts or quick fades between locations.
- The text card swaps content in place, and a lingering scene sometimes has no card at all.
- Day turns to night across a group of scenes as a mood shift.

The exact transition timing could not be measured from 3-second samples.

### Our design

| Transition | When | Spec |
| --- | --- | --- |
| Cut | Within a location, new card | Card out 6 f, new card in 10 f |
| Iris wipe | Location change | Circle closes on the lead's head over 10 f, holds `ink` for 2 f, then opens on the new scene over 10 f. This is our signature move. |
| Slide push | Moving between nearby places | The whole scene slides left by 1920 px over 14 f, ease-in-out, and the new scene slides in behind it |
| Time-of-day dissolve | Day → night | Cross-fade of L0–L2 over 24 f while actors stay in place; lights switch on, staggered by 2 f each |

Rules:
- Transitions sit on musical beats where there is music.
- Never more than one wipe style per video plus cuts.

---

## Quick checklist before rendering

- [ ] No reference characters, outfits, watermark or series name anywhere
- [ ] Palette tokens only (no ad-hoc hex)
- [ ] Outline weights follow the depth table
- [ ] Card top-left, left third clear of characters
- [ ] Every bubble at most 3 words
- [ ] One camera move per beat
