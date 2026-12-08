# Explainer storyboard: a formula for screen-demo tutorial videos

Planning a video that walks the viewer step by step through a process, system, tool, app or bot on screen. **This pipeline produces a page-by-page storyboard script and a shot list, not a video**: the user captures the screenshots and recordings from the list, applies the layout and records the voice-over; cutting or building a slide deck is outside this pipeline (to cut, go back to this skill's general Workflow). If an optional private layer is installed in this skill's folder, follow its routing before starting: its rules add to this file and take priority over it.

## 1. Why the formula works

The video is not a feature tour; it **tells a story that closes**. The viewer follows one concrete case from the first step to the last, always knowing where they are, how far along, and seeing proof. Four pillars:

1. **One case throughout**: the whole video follows a single concrete case (one user, one form, one order) and never jumps between cases. Concrete people and things are easier to remember than abstract features and pull the viewer in.
2. **A fixed context anchor**: a "case info" card sits in a fixed corner and never changes. Whatever system the picture moves to, the viewer knows it is "still the same thing".
3. **Closed-loop progress bar**: the abstract process becomes N steps that light up one by one (not yet -> in progress -> done), giving a constant sense of "moving forward, almost there", which is what keeps people watching to the end.
4. **Show, don't tell**: the center is always the real screen (keep the status bar and the recording dot as proof it really runs); the narration only names the point and does not restate the picture.

## 2. The three-column frame (core layout)

Every beat uses the same three-column frame; only the content changes, never the structure. A constant structure is what makes it feel like one video.

```
+---------------+----------------------+---------------+
| Brand strip   |                      | Loop progress |
| (org/product) |                      | 1 v done      |
|               |                      | 2 * current   |
| Walkthrough   |  Center = evidence   | 3 o not yet   |
| STEP n/N      |  (screen recording / | 4 o           |
| <step name>   |   screenshot, status | 5 o           |
| - line one    |   bar and red dot    +---------------+
| - line two    |   kept, floating on  | Context card  |
|  (2 lines max)|   a blurred copy)    | (stays fixed) |
+---------------+----------------------+---------------+
```

- **Left = narration**: a kicker (`STEP 3/6` or a phase name), the step name in bold, and **at most 2 lines** of plain explanation. Name the point; do not describe what the picture already shows.
- **Center = evidence**: the real screen for this step. On a phone keep the status bar and recording dot; on a desktop keep the window frame. The background is the same picture enlarged and blurred, so its tint follows the content.
- **Right = position**: the upper half is the closed-loop stepper (light up the current step on each page); the lower half is the context card (the same facts for the whole video).

## 3. Structure of the whole video

Give the map first -> deliver on the map -> close the loop:

| Section | Content | Purpose |
|---|---|---|
| Opening title card | Organization or product name, headline, subtitle, a row of pill labels previewing the whole flow (A > B > C) | Give the map; preview the whole |
| Body | Walk the N steps of the loop; split a complex step into sub-steps (for example form filling 1/6 -> 6/6) | One beat per step, advancing frame by frame |
| Close | Every step lit as done, plus one line of summary or result | The satisfaction of a closed loop |

Pacing reference: about 3 minutes, one beat per step. The center column uses a sequence of screenshots with page turns to suggest "operating now"; frame-by-frame recording is not needed. Often there is no voice-over (silence plus background music), with picture and text carrying the story; if there is narration, write it like the two left-column lines and time narration and subtitles per C17.

## 4. Style tokens (example values; swap the whole set)

The colors below are **only an example of a neutral theme**. For a real project replace the whole set with that project's brand colors; the layout structure stays the same.

| Role | Example color | Use |
|---|---|---|
| Primary | `#2563EB` | Brand color, current step in the stepper |
| Dark base | `#0F172A` / `#1E293B` | Dark glass-panel background |
| Accent | `#F59E0B` | Key numbers, emphasis |
| Highlight | `#93C5FD` / `#60A5FA` | Kickers, done ticks |
| Main text | `#111827` | Body text on light cards |
| Secondary text | `#6B7280` / `#374151` | Explanations |
| Surfaces | `#FFFFFF` / `#F9FAFB` / `#E5E7EB` | Light text, cards, dividers |

Style traits: glass cards (glassmorphism), a short accent bar before each kicker, two-language labels when the audience needs them (main language first, the second language as a subtitle), a clean sans-serif for body text and an optional serif for accents (for Chinese text, a CJK family such as Noto Sans CJK / Noto Serif CJK).

## 5. Output format (always these four blocks)

### 5.1 Video skeleton
One sentence: who the case is, which N steps form the loop, which fixed fields the context card holds, and the theme color.

### 5.2 Opening title card spec
Organization or product name, headline, subtitle, pill-label flow (3-5 pills previewing the whole video).

### 5.3 Page-by-page storyboard table
One row per beat:

| # | Loop step (highlighted on the right) | Left kicker + step name | Left explanation (<= 2 lines) | Center picture (what to capture) | Context card state |
|---|---|---|---|---|---|

### 5.4 Shot list
Collect the "center picture" column into one list of screenshots and recordings to capture (which screen, which state, whether the keyboard or a dialog should show), so the user can capture everything in one pass.

## 6. Procedure

1. Ask, if the user has not said: the **case** to follow, the **process steps**, the fixed facts on the **context card**, the **theme color or brand**. If something is missing, use a sensible default and mark it; do not stall.
2. Reduce the process to a **closed loop of 3-6 steps** (more tires the viewer; split complex steps into sub-steps instead of cramming them into a main step).
3. Output the four blocks of section 5; the storyboard table must be usable as a shooting script as is.
4. A plain-text script is enough; save it as a `.md` file if the user wants one.

## 7. Worked example (fictional)

Topic: a community library's book-reservation app.

- **The case**: one reader goes from finding a book to picking it up; the whole video follows this one book.
- **Loop (right column)**: search the catalog -> reserve -> get the ready-for-pickup notice -> scan in at the branch and pick up -> return -> check the borrowing history (6 steps).
- **Context card (lower right, never changes)**: book title, reservation number, pickup branch, due date.
- **Center**: real recordings or screenshots of the app (keep the phone status bar).
- **Opening pills**: Search and reserve > Pick up > Return and history.
- **Theme color**: the app's own brand and accent colors; the rest of the layout stays.
- **Sub-steps**: if "scan in and pick up" shows the self-service kiosk, split it into 1/3 scan the library card -> 2/3 scan the book barcode -> 3/3 take the receipt.

## 8. Boundaries

- To turn it into a video: once the footage is captured from the storyboard table, return to this skill's Workflow (`SKILL.md`); pacing and transitions in `editing_grammar.md` and `transitions.md`, title cards in `effects_filters.md`.
- A motion-graphics or HTML-composited version can be handed to an animation or video-compositing tool the user has installed separately; this pipeline covers only the narrative and the storyboard.
