# Cheat Sheet YAML Format

Each file in `sheets/<slug>.yaml` is the **single source of truth** for a printable cheat sheet in all languages (`en`, `ru`, ...), including its diagram specifications.

Rendering a sheet with `tools/render_sheet.py`:
1. Extracts every inline diagram and move-strip specification, deduplicates identical specs, invokes `cubegen` **once** to write persistent vector SVGs into `assets/diagrams/<slug>/`, and prunes unused `*.svg` files in that directory (disable with `--no-prune`).
2. Renders one PDF per language with automatic per-page density fitting.

```bash
# Build all languages for one guide
python3 tools/render_sheet.py sheets/pyraminx-beginners.yaml \
  --out-pattern "{lang}/pdf/{slug}.pdf" --strict

# Build a single language to a specific file
python3 tools/render_sheet.py sheets/pyraminx-beginners.yaml \
  --lang en -o en/pdf/pyraminx-beginners.pdf --strict
```

`cubegen` is located via `--cubegen`, `$CUBEGEN`, or `PATH`.

---

## Top-Level Fields

```yaml
defaults: "pzl=3"                  # Inherited cubegen defaults for all diagrams in this file
page_size: a4                      # Optional: a4 (default) or letter
diagrams_dir: assets/diagrams/...  # Optional: defaults to assets/diagrams/<yaml-stem>
auto_fit: true                     # Optional: auto-scale page density to fit (default: true)

title:
  en: "Document Title"
  ru: "Заголовок документа"
footer:
  en: "Arranged by Alexei Ababilov"
  ru: "Составитель: Алексей Абабилов"

# Single-page guide:
sections: [ ... ]

# Or multi-page guide:
pages:
  - subtitle:                      # Optional right-aligned red page subtitle
      en: "First Two Layers"
      ru: "Первые два слоя"
    sections: [ ... ]
```

---

## Localization (`en`, `ru`, ...)

Any text field (`title`, `footer`, `subtitle`, `hint`, `intro`, `text`, `note`, `after`, `caption`) accepts either:
* A **plain string** (shared across all languages), or
* A **language map** (`{ en: "...", ru: "..." }`).

List fields (`bullets`, `items`, `numbered_intro`) accept `{ en: [...], ru: [...] }`.
Missing translations for a requested `--lang` raise an error immediately.

---

## Inline Markup

All prose strings support lightweight inline formatting:
* `**bold**`
* `*italic*`
* `{red:accent text}` — accent color (`#c0392b`), do not nest `{red:...}` inside `{red:...}`
* `{muted:secondary text}` — muted gray
* `\n` — explicit line break

---

## Diagrams & Move Strips

Diagrams and move strips are written **inline** as `cubegen` specs:

* **Move strip** (`strip:`): bare algorithm string (no `=`), e.g. `"U R U' R'"`, `"(U R U' R') x3"`, or multi-line via `;` (`"f (U R U' R'); S' (U R U' R') F'"`).
  * Automatically slugified into `alg-<moves>.svg` (lowercase wide/tip moves get a `w` suffix to stay safe on case-insensitive filesystems, e.g. `d` → `alg-dw.svg`, `D` → `alg-d.svg`).
  * Identical move strips anywhere in the file are automatically deduplicated.
* **Puzzle state diagram** (`figure:`, `goal:`): either a bare `cubegen` `key=value` spec string or an object:
  ```yaml
  figure:
    id: ocll-sune                  # Optional stable filename slug (recommended for web guides)
    spec: 'view=plan stage=oll case="(R U R'' U) R U2'' R''"'
    caption:                       # Optional caption below the diagram
      en: "**Top view**"
      ru: "**Вид сверху**"
  ```
  * If `id` is omitted, a contextual slug is generated automatically (e.g. `stage2-case1.svg`).

---

## Section Types

### 1. `basics`
Introductory box with bullets on the left, an optional overview `figure`, and 1–2 white reference `boxes` (e.g. core triggers or basic moves) on the right.

```yaml
- type: basics
  title: { en: "Cube Basics:", ru: "Ориентиры кубика:" }
  bullets:
    en: ["..."]
    ru: ["..."]
  figure: { id: top-view, spec: "stage=full", caption: { en: "...", ru: "..." } } # optional
  boxes:
    - title: { en: "Right 4-moves", ru: "Правая четвёрка" }
      strip: "U R U' R'"
      caption: { en: "...", ru: "..." }
```

### 2. `stage`
Primary content card with a bold `title` on the left, an optional red `hint` on the right, optional `intro` / `bullets` / `goal` diagram on the left, and a `body` of inner blocks.

```yaml
- type: stage
  title: { en: "Stage 2. Yellow Edges", ru: "Этап 2. Жёлтые рёбра" }
  hint: { en: "Matching side color faces you", ru: "Боковой цвет ребра смотрит на нас" }
  intro: { en: "...", ru: "..." }        # optional
  goal: { id: stage2-goal, spec: "..." } # optional left-column goal diagram
  bullets: { en: [...], ru: [...] }      # optional
  side_strip: [ ... ]                    # optional boxed figure strip to the right of bullets
  body:
    - type: case_grid | pattern_grid | alg_rows | step_strip | bullets | text
```

**Compact variant** (`layout: compact`) — single horizontal bar `[figure | title + text | strip]`, useful for short final stages (e.g. Pyraminx "Twist the Tips"):

```yaml
- type: stage
  layout: compact
  figure: { id: stage4-tips, spec: 'stage=full alg="u l r b"' }
  title: { en: "Stage 4. Twist the Tips", ru: "Этап 4. Поворачиваем уголки" }
  text: { en: "...", ru: "..." }
  strip: "u l r b"
```

### 3. `tips`
Red-bordered callout box for tips and troubleshooting notes.

```yaml
- type: tips
  title: { en: "Troubleshooting Tips:", ru: "Подсказки:" }
  items:
    en: ["..."]
    ru: ["..."]
```

### 4. `legend`
Full-width move-notation legend card, optionally anchored to the bottom of the page (`anchor: bottom`).

```yaml
- type: legend
  anchor: bottom            # optional: pin to bottom of the page when space permits
  title: { en: "Move Notation", ru: "Обозначения ходов" }
  strip: "R L U D F B M E S; R' L' U' D' F' B' M' E' S'"
  note: { en: "...", ru: "..." } # optional
```

---

## Inner Blocks (inside `stage.body`)

### `case_grid`
Equal-height gray subcards arranged side-by-side (2 or 3 columns).

```yaml
- type: case_grid
  strip_position: below   # optional: below (default), beside, or left
  cases:
    - figure: 'stage=fl case="U R U'' R''"'
      text: { en: "...", ru: "..." }
      strip: "U R U' R'"  # optional
```

### `pattern_grid`
Multi-row grid (`columns: 2` by default) of equal-height gray subcards showing a 3D diagram on the left and a bold title + move notation (`alg`) on the right.

```yaml
- type: pattern_grid
  columns: 2
  cases:
    - figure: { id: pat-checkerboard, spec: 'alg="M2 E2 S2"' }
      icon: assets/icons/f2l/depot.svg    # optional static SVG icon aligned right of title
      title: { en: "1. Checkerboard", ru: "1. Шахматка" }
      alg: "M2 E2 S2"
      text: { en: "...", ru: "..." }      # optional dark description line
      note: { en: "...", ru: "..." }      # optional muted secondary note
```

### `alg_rows`
Stacked gray subcards — one per algorithm/case, or one per step in a multi-step sequence.

```yaml
- type: alg_rows
  strip_side: right       # optional: left (default) or right
  rows:
    # Single-algorithm row (or strip-free notation row with title + alg + text + note):
    - figure: { id: pll-h, spec: "..." } # optional
      icon: assets/icons/f2l/depot.svg    # optional static SVG icon between figure and text
      title: { en: "...", ru: "..." }     # optional (strip-free notation mode)
      alg: "(M2' U') (M2' U2') (M2' U') M2'" # optional large bold alg (strip-free mode)
      text: { en: "...", ru: "..." }
      note: { en: "...", ru: "..." }      # optional muted note (strip-free mode)
      strip: "(M2' U') (M2' U2') (M2' U') M2'" # optional (omit for notation-only row)

    # Multi-step row (e.g. Y-perm halves or Pyraminx Stage 3 Case 2):
    - figure: { id: pll-y, spec: "..." }
      intro: { en: "...", ru: "..." }
      steps:
        - strip: "F (R U' R' U') (R U R' F')"
          text: { en: "...", ru: "..." }
      after: { en: "...", ru: "..." }    # optional closing line
```

### `step_strip`
Horizontal row of figures, highlighted algorithm boxes (`box:`), or inline step cards (`card:`).

```yaml
- type: step_strip
  items:
    - id: stage5-dot
      spec: "..."
      caption: { en: "**Dot**", ru: "**Точка**" }
    - box:
        title: { en: "Yellow Cross Algorithm", ru: "Алгоритм жёлтого креста" }
        strip: "F (U R U' R') F'"
```

### `text` & `bullets`
Standalone paragraph (`{ type: text, text: ... }`) or list (`{ type: bullets, items: ... }`) between inner blocks.

---

## Notes on Potential Schema Simplifications

After migrating three diverse guides (`pyraminx-beginners`, `3x3-beginners`, and `3x3-2look-oll-pll`), a few opportunities exist to shrink the schema and renderer further without losing information:

1. **Reduce `case_grid` layout modes:** `strip_position: left` is only used once (3×3 Stage 2 White Cross). Rendering it as `strip_position: below` (same as Stage 3 and Pyraminx Stage 2) removes a one-off layout branch.
2. **Unify `step_strip` variants:** `step_strip` currently handles three distinct shapes (`boxed` figure row, `box:` alg callout, and `card:` step pairs). Replacing `card:` pairs with a 2-column `case_grid` and keeping `step_strip` purely for horizontal figure rows + optional alg box simplifies both the spec and the renderer.
3. **Standardize `alg_rows` fields:** `text` and `note` are currently synonyms on single-strip rows; standardizing on `text` (with optional `intro` / `steps` / `after` for multi-step rows) removes redundant keys.
4. **Keep `basics`, `stage`, `tips` as the 3 top-level section types:** Across all guides, these three map 1-to-1 to how readers scan a cheat sheet and require zero layout tuning per guide.
