# News37 — "Soft Focus" design handoff

**For:** Claude Code, implementing the News37 home page ("Latest news") in **Vue 3 + Bootstrap 5.3**.
**Files in this bundle:**

| File | What it is |
|---|---|
| `BRIEF.md` | This spec: tokens, components, behaviour, accessibility rules |
| `theme.css` | The complete theme layer. Load **after** Bootstrap. Overrides `--bs-*` variables and adds `n37-*` component classes |
| `reference.html` | Static, working reference page (Bootstrap CDN + `theme.css`). Open it in a browser to see the target; port its markup into Vue components |

The goal: the Vue app should look like `reference.html` at every width. Use Bootstrap for layout/grid/navbar collapse and `theme.css` for the look. Do not add other UI libraries, icon fonts or images beyond what's listed here.

---

## 1. Feel

Gentle and reassuring: rounded cards, warm paper tones and pastel image tints soften the news without hiding it. Sage green is the single action colour; a rose heart marks saved stories. Generous spacing and clear hierarchy (headline → source/category/date → summary).

## 2. Design tokens

All defined as CSS custom properties in `theme.css` (`:root`). Use the variables, never hard-coded hex values, in components.

| Token | Hex | Use |
|---|---|---|
| `--n37-bg` | `#F5F3EE` | Page background |
| `--n37-surface` | `#FFFFFF` | Cards, inputs, chips |
| `--n37-text` | `#2B2F36` | Body and headline text |
| `--n37-muted` | `#5E6470` | Meta, summaries, placeholders (5.9:1 on white) |
| `--n37-primary` | `#3F6B5C` | Buttons, active chip, active page, links, focus ring |
| `--n37-primary-hover` | `#345A4D` | Hover state of primary |
| `--n37-accent` | `#FBEFE8` | Background of cards **without** an image |
| `--n37-border` | `#E5E0D6` | Hairlines |
| `--n37-control-border` | `#8C8A84` | Text input outline (meets 3:1 non-text contrast) |
| `--n37-chip-border` | `#D6D0C4` | Chip, heart, pagination outlines |
| `--n37-tag-bg` / `--n37-tag-fg` | `#E8F0EC` / `#2F5446` | Category tag pill |
| `--n37-fav` / `--n37-fav-bg` | `#A63D50` / `#FBE7EA` | Favourited heart |
| `--n37-footer-bg` | `#EDEAE2` | Footer band |
| `--n37-img-1…4` | `#DCEFE6` `#F8E1D4` `#E6E1F5` `#DDEBF7` | Image placeholder / loading tints, cycled by card index |

**Type (Google Fonts):** headings **Nunito** 800; body **Source Sans 3** 400/600/700.
**Radii:** cards 22px; buttons, inputs, chips, tags, pagination fully rounded (pill); heart circular.
**Card shadow:** `0 1px 2px rgba(43,47,54,.06), 0 8px 24px rgba(43,47,54,.07)`; no card border.

## 3. Page structure (top to bottom)

1. **Navbar** — `navbar-expand-md`. Left: brand "News37" (Nunito 800, sage) + "Home" link (active = 3px sage underline). Right: logged out → "Log in" (`btn-outline-n37`) + "Sign up" (`btn-primary`); logged in → username text + "Log out" button. Below `md` it collapses behind a 44×44 toggler with `aria-label="Open menu"` and `aria-expanded`.
2. **Heading** — `h1` "Latest news" (clamp 36–50px), subtitle "Headlines from across the UK, updated daily" in muted.
3. **Search** — visible `<label>` "Search articles", pill input (48px tall) + "Search" primary button, inside `<form role="search">`. Max width 640px.
4. **Category filter** — `<fieldset>` with visible `<legend>` "Filter by category". Chips: All, UK, World, Politics, Business, Technology, Science, Sport, Entertainment. Each chip is a `<button type="button">` with `aria-pressed`; exactly one is pressed (default "All"). On mobile the chip row scrolls horizontally instead of wrapping.
5. **Article grid** — `row row-cols-1 row-cols-md-2 row-cols-lg-3 g-4` (1 / 2 / 3 per row). 9 cards per page.
6. **Pagination** — Previous, page numbers, Next; current page `aria-current="page"`; Previous disabled on page 1 (dashed outline).
7. **Footer** — brand + "News37 brings together headlines from UK news RSS feeds. Every article links to its original publisher."

## 4. Article card (`.n37-card`)

Order inside the card body is fixed — it is the visual hierarchy:

1. **Image** (when present): 16:9, `object-fit: cover`, `.n37-card-img`. Decorative → `alt=""`, since the headline already describes it. While loading or on error, show the tint colour.
2. **Headline** `h3.n37-card-title` > link to the original article; clamp **2 lines**.
3. **Meta row** `.n37-meta`: source name (plain text, bold, no publisher logos) · category tag pill · `<time datetime="ISO">` formatted `19 Nov 2026, 15:45` (`en-GB`, day month-short year, 24h).
4. **Summary** `.n37-summary`; clamp **3 lines**; strip any HTML from the RSS description first.
5. **Footer row**: "Read on {source}" link (opens the publisher URL, `target="_blank" rel="noopener"`), and the heart button on the right.

**No-image variant:** add `.n37-card--noimg` (peach fill, slightly larger headline, white tag). Don't render an empty image box.

**Heart button:** `<button class="n37-heart" type="button" aria-pressed="true|false" aria-label="Save to favourites | Remove from favourites">` with the inline SVG from `reference.html`. Styling keys off `aria-pressed`, so toggling that attribute is all the state change needed. Logged-out users who click it should be sent to log in.

## 5. Suggested Vue component split

```
App.vue
├─ AppNavbar.vue        props: user (null = logged out); emits: logout
├─ views/HomeView.vue   owns query, category, page, articles, favourites
│   ├─ PageHeader.vue   title, subtitle
│   ├─ SearchBar.vue    v-model query; emits submit
│   ├─ CategoryFilter.vue  v-model category; renders chips with aria-pressed
│   ├─ ArticleCard.vue  props: article, isFavourite, index; emits toggle-favourite
│   └─ PaginationNav.vue   props: page, totalPages; emits change
└─ AppFooter.vue
```

`ArticleCard` picks `.n37-card--noimg` when `!article.imageUrl`, and uses `index % 4` to choose the placeholder tint.

## 6. Accessibility rules (must hold)

- All text/UI pairs above meet WCAG AA (checked: body 13.4:1, muted 5.9:1 on white and ≥4.9:1 on every tinted surface, primary on white 6.1:1, white on primary 6.1:1, tag 7.3:1, favourited heart ≥5:1, input outline 3.5:1).
- Visible keyboard focus everywhere: `:focus-visible` = 3px sage outline, 3px offset (already in `theme.css`; don't remove outlines).
- Every input has a visible `<label>`; the chip group has a visible `<legend>`.
- Icon-only controls (heart, navbar toggler) have `aria-label` and a 44×44px target.
- One `h1` per page; card titles are `h3`.
- Use real `<button>` and `<a href>` elements, never clickable `div`s.
- Respect `prefers-reduced-motion` if any transitions are added.

## 7. Out of scope for this bundle

Article detail, login/sign-up pages and comments aren't designed yet. Reuse these tokens and components (cards, pill buttons, labelled inputs) so they stay consistent.
