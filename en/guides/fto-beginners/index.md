---
title: "FTO: Beginner's Bencisco Method"
description: Companion guide to solving the Face-Turning Octahedron (FTO) using the beginner Bencisco method, for experienced 3×3/4×4 cubers.
alt_url: /ru/
---

# FTO: Beginner's Bencisco Method

This guide is a structured companion to beginner Bencisco video tutorials, written for solvers who already know 3×3 and ideally 4×4 cubes. Many FTO stages are intuitive; this reference gives you the grips, exact recognition patterns, and verified algorithms so you don't get lost mid-solve.

All diagrams use the standard DaYan / DianSheng color scheme and 120° turns (every outer face, wide layer `Rw`, or middle slice `Rs` returns to itself in 3 turns, so moves are only clockwise `X` or counterclockwise `X'`).

---

## Puzzle Basics & DaYan Colors

* **Pieces:** **6 corners** (4 colors), **12 edges** (2 colors — **edges never flip**), and **24 triangles** (1 color).
* **Two independent face orbits** (pieces never leave their orbit):
  * **Orbit 1:** white, grey, orange, green
  * **Orbit 2:** yellow, blue, red, purple
* **Opposites:** white ↔ yellow, blue ↔ green, red ↔ orange, grey ↔ purple.
* **Halves of a center:** every center hexagon has **3 edges + 3 triangles**, split into a **large trapezoid (trap)** (2 edges + 1 triangle) and a **small trap** (1 edge + 2 triangles).
* **Triple:** **1 corner + 2 triangles**.

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Trapezoid (trap)</strong><br>
      <img src="img/basics-traps.svg" alt="Large trap vs small trap" width="145"><br>
      <em>Small trap (top):</em> 1 edge + 2 triangles<br>
      <em>Large trap (bottom):</em> 2 edges + 1 triangle
    </td>
    <td align="center" width="50%">
      <strong>Triple</strong><br>
      <img src="img/basics-triple.svg" alt="FTO triple anatomy" width="145"><br>
      1 corner (4 colors) + 2 triangles
    </td>
  </tr>
</table>

---

## Stage 1. First Center (white)

An experienced cuber can build two traps intuitively, just follow this build order:

1. **Build the large trap on the top face first** — starting with the **red and blue** edges is easiest because, just like on a 3×3 with white on the top and red in front, blue sits on your right.
2. **Regrip** to place the finished large trap safely on the **left face** so you don't accidentally break it.
3. **Build the small trap** (the purple edge + the remaining 2 white triangles) on the free top face and join it to the large trap to finish the white center.
4. Keep the completed white center on your **left** for Stage 2.

<table>
  <tr>
    <td align="center" width="33%">
      <img src="img/stage1-large-trap-top.svg" alt="Large trap on top face with red and blue edges" width="135"><br>
      <strong>1. Large trap on top</strong><br>
      Locks the edge color order (red &amp; blue).
    </td>
    <td align="center" width="33%">
      <img src="img/stage1-large-trap-left.svg" alt="Large trap with red and blue edges parked on left face" width="135"><br>
      <strong>2. Regrip to left face</strong><br>
      Protects it while building small trap.
    </td>
    <td align="center" width="33%">
      <img src="img/stage1-goal.svg" alt="Completed white center" width="135"><br>
      <strong>3. Goal (white on left)</strong><br>
      Both traps joined.
    </td>
  </tr>
</table>

---

## Stage 2. First 2 Triples

Build any two white triples intuitively — use whichever two white corners and triangles pair up easiest on your solve.

### Building a Triple

1. Hold the white center in your **left hand** (top triangle's corner pointing left, flat base on the right) and bring any white corner to the **front-right working spot** (for example, the white–blue–orange–purple corner with blue facing the middle slice `Rs`).
2. **Pair the 1st triangle** using the middle slice (`Rs` / `Rs'`). If there is no matching triangle in `Rs`, find one in the `U` layer (or rotate the whole puzzle around white to check another slot), hide the corner down (`R'`), turn `U` / `U'` to move that triangle into `Rs`, and bring the corner back (`R`) to pair.
3. **Flip the pair onto the right face (`U' R'`):** turn `U'` to swing the pair to back-right onto the outer `R` face, then do `R'` to bring the corner back to the front working spot flipped — now the blue pair stays protected on `R` while purple faces `Rs`.
4. Repeat step 2 with `Rs` to attach the second matching triangle (in our example, purple) and complete the triple.

<table>
  <tr>
    <td align="center" width="33%">
      <img src="img/stage2-pair.svg" alt="White-blue-orange-purple corner paired with blue triangle in Rs" width="135"><br>
      <strong>1. Pair 1st triangle</strong><br>
      Example: white–blue–orange–purple corner paired with blue in <code>Rs</code>.
    </td>
    <td align="center" width="33%">
      <img src="img/stage2-park-up.svg" alt="Pair swung to back-right with U prime onto R face" width="135"><br>
      <strong>2. Move back with <code>U'</code></strong><br>
      Swings the pair onto the outer <code>R</code> face.
    </td>
    <td align="center" width="33%">
      <img src="img/stage2-flip-rp.svg" alt="Corner returned flipped with R prime, blue pair safe on R, purple facing Rs" width="135"><br>
      <strong>3. Return with <code>R'</code></strong><br>
      Blue pair is safe on <code>R</code>; purple now faces <code>Rs</code>.
    </td>
  </tr>
</table>

### Inserting & Parking Both Triples

1. Align the matching empty corner slot between the triple's two edge colors on the white center and drop the completed triple straight in (verifying white matches white and both triangles match their edges).
2. Keeping white in your left hand, re-orient the whole puzzle so the solved triple sits safely at the **bottom**, then build and insert a second white triple the same way.
3. Finish with **both solved triples parked at the bottom** and the **3rd slot open at the top** so Stage 3 can freely use `U/U'`, `R/R'`, `Rs/Rs'`, and `Rw/Rw'`.

<p align="center">
  <img src="img/stage2-goal.svg" alt="White on left, 2 solved triples at bottom, empty slot on top" width="155"><br>
  <strong>Stage 2 Goal:</strong> white on left, 2 triples parked at bottom, 3rd slot open at top.
</p>

---

## Stage 3. Three Right Centers

Hold white on the **left** and both solved triples at the **bottom**. Build all three remaining Orbit-1 centers (**grey**, **orange**, **green**) using only **`U/U'`**, **`R/R'`**, **`Rw/Rw'`**, and **`Rs/Rs'`** moves so the white center and bottom triples stay intact.

You can start with any of the three centers, though starting with **grey** is the convention of this guide.

<p align="center">
  <img src="img/stage3-grip.svg" alt="Stage 3 grip: white on left, 2 solved triples at bottom, top face visible" width="155"><br>
  <strong>Stage 3 Grip:</strong> white on the left, solved triples at the bottom, top face open for <code>U/U'</code>, <code>R/R'</code>, <code>Rw/Rw'</code>, <code>Rs/Rs'</code>.
</p>

### 3A. First Right Center (grey)

Building the **large trap first, then the small trap** is a good habit for setting the edge color order right away, though beginners easily mix it up — **do not worry if the edge order ends up swapped**, since the fix at the end of Stage 3 handles it cleanly.

1. Build a **large trap** on the top face, align it to the left side with `U/U'` (into the `Rs` slice), and turn **`Rs`** to park it in the back.
2. Build the **small trap** on the top face (keeping the large trap safe in the back — use `U/U'` and `R/R'`, or immediately restore `Rs` if you pull a piece from it), align it to the right side with `U/U'` (into the `R` slice), and turn **`R`** to join it with the large trap. Your completed grey center is now parked in the back, ready for 3B.


### 3B. Last 2 Centers (orange & green)

Your completed **grey** center is in the **back**, so **green** will be built on **top** (`U`) and **orange** will face you. Just like solving the last two centers on a **4×4 cube** with white on the left, green sits on top and orange sits in front:

<table>
  <tr>
    <td align="center" width="50%">
      <img src="img/stage3-4x4-ref.svg" alt="4x4 reference orientation: white left, green top, orange front" width="135"><br>
      <em>4×4 reference:</em> white on left, green on top, orange in front.
    </td>
    <td align="center" width="50%">
      <img src="img/stage3-fto-ref.svg" alt="Solved FTO reference orientation: white left, green top, orange front" width="145"><br>
      <em>Solved FTO:</em> white on left, green on top, orange in front.
    </td>
  </tr>
</table>

1. **Intuitive reduction:** Unlike a 4×4, you cannot build a full small trap on top and drop it straight in (FTO has no 180° `R U2 R'` turn — building a small trap on top is a dead end). Instead, build mostly intuitively using `R U R'` / `R U' R'` style triggers until you reach **one of the two 3-move finish cases** below (always leaving 1 orange triangle next to a **3-piece half** on the front, and the matching orange pair on top):

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Case 1: <code>R U R'</code></strong><br>
      <img src="img/stage3-l2c-case1.svg" alt="L2C Case 1: top-right orange on front, top-left pair on top" width="110">
    </td>
    <td align="center" width="50%">
      <strong>Case 2: <code>R U' R'</code></strong><br>
      <img src="img/stage3-l2c-case2.svg" alt="L2C Case 2: bottom-right orange on front, left pair on top" width="110">
    </td>
  </tr>
</table>

### Check & Fix Swapped Center Edges

1. **Orient yellow edges:** Bring each of the three right centers (grey, orange, green) to the free top face with `Rw`/`Rw'` and turn `U`/`U'` so its **yellow edge points right**.
2. **Check edge order:** Use `Rw` or `Rw'` to align the three centers with the **two solved bottom triples** (keeping white in your left hand), and check non-yellow edges of two centers directly against the adjacent solved triples. Every edge must match its neighboring solved triple.
3. **Fix swapped edges (if needed):** Either **all three centers are correct**, or **exactly two centers have swapped edges**. If two are wrong, use `Rw`/`Rw'` to place the **two wrong centers on the top and front** (leaving the correct center in the back) and execute:

   * **`Rs U' R U Rw' U R U' R'`**

   <p align="center">
     <img src="img/strip-edge-fix.svg" alt="Edge-order fix: Rs U' R U Rw' U R U' R'" width="520">
   </p>

4. **Re-align afterward:** The algorithm rotates the yellow edges out of place, so bring each fixed center back to the top face (`Rw`/`Rw'`), turn its **yellow edge back to the right** (`U`/`U'`), and realign all three centers with the solved bottom triples (`Rw`/`Rw'`).

---

## Core 4-Move Triggers

From Stage 4 onward, **regrip** so **white is on the bottom** and **yellow is on top**, with the top yellow triangle's corner pointing toward you and its flat base in the back.

Two 4-move triggers power almost everything left in the solve — **both cycle the 3 upper triples, flip front + back-right, and leave back-left unflipped**:

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Hedge (<code>R B' R' B</code>)</strong><br>
      <img src="img/l3t-hedge.svg" alt="Hedge cycles CCW, flips front and back-right" width="145"><br>
      <img src="img/strip-hedge.svg" alt="Hedge moves: R B' R' B" width="230"><br>
      Cycles <strong>CCW</strong>; flips <strong>front + back-right</strong>; <strong>back-left</strong> stays unflipped.
    </td>
    <td align="center" width="50%">
      <strong>Sledge (<code>R' L R L'</code>)</strong><br>
      <img src="img/l3t-sledge.svg" alt="Sledge cycles CW, flips front and back-right" width="145"><br>
      <img src="img/strip-sledge.svg" alt="Sledge moves: R' L R L'" width="230"><br>
      Down-down-up-up. Cycles <strong>CW</strong>; flips <strong>front + back-right</strong>; <strong>back-left</strong> stays unflipped.
    </td>
  </tr>
</table>

*Note: Because Hedge and Sledge flip the exact same two positions (`front` and `back-right`), you can use whichever trigger feels faster for Stages 4–5. The descriptions below use **Hedge** by default.*

---

## Stage 4. Last Bottom Triple

Keep **white on the bottom** and **yellow on top**.

1. **Build the triple intuitively:** Pair the last white corner with its two remaining triangles using `U` moves and **Hedge** (or **Sledge**) — flip triangles between `U` and the middle slice as needed while keeping an already-built pair safe in **back-left**. *(If the white corner or a needed triangle is trapped in the empty bottom slot, insert any dummy triple to kick it out, then restore centers.)*
2. **Safe insertion (like 3×3 F2L):** Never drop a triple straight down into the bottom slot or you will twist a side center. Instead, rotate the puzzle to put the completed triple in the **front-top** corner, align the empty bottom slot to the front-right or front-left with `D`, and insert it with the matching 4-move mirror (*hide → open slot → insert → close*):

<table>
  <tr>
    <td align="center" width="32%">
      <img src="img/stage4-goal.svg" alt="Stage 4 Goal: white bottom complete" width="130"><br>
      <strong>Goal:</strong> full bottom layer solved.
    </td>
    <td align="center" width="34%">
      <strong>Inserts into front-right (<code>L R L' R'</code>)</strong><br>
      <img src="img/stage4-setup-right.svg" alt="Setup for front-right insertion: white faces left" width="110"><br>
      <img src="img/strip-lbt-right.svg" alt="L R L' R'" width="200"><br>
      Use when white faces <strong>left</strong> (goes right).
    </td>
    <td align="center" width="34%">
      <strong>Inserts into front-left (<code>R' L' R L</code>)</strong><br>
      <img src="img/stage4-setup-left.svg" alt="Setup for front-left insertion: white faces right" width="110"><br>
      <img src="img/strip-lbt-left.svg" alt="R' L' R L" width="200"><br>
      Use when white faces <strong>right</strong> (goes left).
    </td>
  </tr>
</table>

Undo any `D` alignment turn afterward to restore the bottom layer.

---

## Stage 5. Pair Formation

Form **3 pseudopairs** out of the last layer pieces: each **pseudopair** is a corner with a **non-yellow** sticker on the side, paired with **any non-yellow** triangle directly below it (the colors do not need to match).

1. **Build & protect:** Find a non-yellow corner in `U`, turn `U` to place it above any non-yellow middle triangle, and flip the pair onto `U` using **Hedge** (or **Sledge**). When placing the 2nd pair on top, keep the 1st pair safe in **back-left**.
2. **Leave the 3rd pair on the side:** All 3 pairs cannot sit on top simultaneously, so stop with **2 non-yellow pseudopairs on top** and the **3rd non-yellow pair on the side**.
3. **Stuck / "1-flip" (only yellow triangles remain under your 3rd corner):** Protect **1 built pair in back-left**, trigger **Hedge** (or **Sledge**) to break up the other pair and separate the stuck pieces, then rebuild. *(Lookahead tip: before flipping your 2nd pair onto `U`, check that the 3rd corner won't be trapped with no non-yellow triangles available.)*

<p align="center">
  <img src="img/stage5-goal.svg" alt="Top-down view: 2 non-yellow pseudopairs on the right and 3rd on back-left" width="145"><br>
  <strong>End of Stage 5:</strong> 2 pseudopairs on top (placed on right) + 3rd on back-left.
</p>

---

## Stage 6. Top Layer (Yellow Face & Corners)

Turn the puzzle so **both top pseudopairs sit on your right** (`back-right` and `front`). Look at the two highlighted corner stickers on the right bar (`R`) to see which one matches the side center below it — **the matching corner moves first**:

<table>
  <tr>
    <td align="center" width="33%">
      <strong>1. Front corner matches</strong><br>
      <img src="img/stage6-case1-hedge.svg" alt="Stage 6 Case 1: front right-bar corner matches grey center (Hedge)" width="130"><br>
      <img src="img/strip-hedge.svg" alt="R B' R' B" width="180"><br>
      Do <strong>Hedge (<code>R B' R' B</code>)</strong> — yellow face & corners solved.
    </td>
    <td align="center" width="33%">
      <strong>2. Back corner matches</strong><br>
      <img src="img/stage6-case2-sledge.svg" alt="Stage 6 Case 2: back right-bar corner matches grey center (Sledge)" width="130"><br>
      <img src="img/strip-sledge.svg" alt="R' L R L'" width="180"><br>
      Do <strong>Sledge (<code>R' L R L'</code>)</strong> — yellow face & corners solved.
    </td>
    <td align="center" width="33%">
      <strong>3. Neither matches</strong><br>
      <img src="img/stage6-case3-none.svg" alt="Stage 6 Case 3: neither right-bar corner matches grey center" width="130"><br>
      Regrip the puzzle so both top pseudopairs are in the <strong>back</strong> and do <strong>Hedge + Sledge</strong>.
    </td>
  </tr>
</table>

---

## Stage 7. Last Triangles (2 Algorithms)

Only the last 3 non-yellow middle triangles remain (`0` solved = skip, **2-swap**, or **3-cycle**):

### Case 1. Adjacent 2-Swap — `Rw U R' U' Rs' U R U' R'`
*(Exact same algorithm as 3×3 OLL 28 Arrow)*

Hold **yellow in your left hand**, with the top triangle's flat base on the left and corner pointing right; the 2 swapped triangles sit directly below the top layer.

<table>
  <tr>
    <td align="center" width="24%">
      <img src="img/stage7-2swap.svg" alt="2-swap grip: yellow in left hand, top triangle apex right" width="120"><br>
      <strong>Grip: yellow on left</strong>
    </td>
    <td align="center" width="24%">
      <img src="img/stage7-2swap-plan.svg" alt="2-swap pattern: back-left and back-right triangles swapped" width="120"><br>
      <strong>2-swap pattern</strong>
    </td>
    <td align="left" width="52%">
      <img src="img/strip-2swap.svg" alt="Rw U R' U'; Rs' U R U' R'" width="360">
    </td>
  </tr>
</table>

### Case 2. 3-Cycle around Yellow — `U' R U' Rs U R' U' Rs' U'`

Hold the top triangle with its flat base on the left and corner pointing right, **yellow facing front-right** and **white back-left** (3 clean parallel slices). This alg solves a clockwise 3-cycle, so counterclockwise simply runs it twice.

<table>
  <tr>
    <td align="center" width="24%">
      <img src="img/stage7-3cycle.svg" alt="3-cycle grip: yellow facing front-right, white back-left, top triangle apex right" width="120"><br>
      <strong>Grip: yellow front-right</strong>
    </td>
    <td align="center" width="24%">
      <img src="img/stage7-3cycle-plan.svg" alt="3-cycle pattern: front, back-right, and back-left triangles cycle" width="120"><br>
      <strong>3-cycle pattern</strong>
    </td>
    <td align="left" width="52%">
      <img src="img/strip-3cycle.svg" alt="U' R U' Rs; U R' U' Rs' U'" width="360">
    </td>
  </tr>
</table>

---

## DaYan Standard Center Reference (Clockwise Edge Order)

<table>
  <tr>
    <td align="center" width="25%">
      <img src="img/ref-white.svg" alt="White center clockwise order" width="105"><br>
      <strong>White</strong><br>
      purple → blue → red
    </td>
    <td align="center" width="25%">
      <img src="img/ref-grey.svg" alt="Grey center clockwise order" width="105"><br>
      <strong>Grey</strong><br>
      blue → yellow → red
    </td>
    <td align="center" width="25%">
      <img src="img/ref-orange.svg" alt="Orange center clockwise order" width="105"><br>
      <strong>Orange</strong><br>
      yellow → blue → purple
    </td>
    <td align="center" width="25%">
      <img src="img/ref-green.svg" alt="Green center clockwise order" width="105"><br>
      <strong>Green</strong><br>
      yellow → purple → red
    </td>
  </tr>
</table>

---

## Visual Move Notation

<p align="center">
  <img src="img/fto-legend.svg" alt="FTO move notation: U U' R R' Rs Rs' Rw Rw'" width="680">
</p>

* **Left slant `\`** (Stage 3) = top triangle corner on the left (white on left); **right slant `/`** (Stage 7) = top triangle corner on the right (yellow on left for 2-swap, or facing front-right for 3-cycle).
* **`R` / `R'`** = outer right face, **`Rs` / `Rs'`** = middle slice, **`Rw` / `Rw'`** = wide 2-layer right (two arrows).
* **Square top-view tiles** (Triggers, Stage 4, Stage 6): **white arrows** = first 2 moves, **yellow arrows** = return moves.
