# Typst Workbook Authoring Reference (`exam-workbook-maker`)

Consult this guide when writing `chapters/*.typ` files for Typst 0.15+.

## 1. Critical Typst 0.15 Math Traps

| Symbol / Construct | WRONG in Typst 0.15 | CORRECT in Typst 0.15 |
| :--- | :--- | :--- |
| Overbar / conjugate / closure | `bar(x)` (renders `|x|`!) | `overline(x)`, `overline(A)`, `overline(z)` |
| Partial derivative | `diff f / diff x` (`diff` removed in 0.14+) | `(partial f)/(partial x)` or `partial f / partial x` |
| Curly phi ($\varphi$) | `varphi` (unknown variable) | `phi` (straight phi is `phi.alt`) |
| Bold upright number sets | `$R$`, `$N_+$` (renders italic) | `$RR$`, `$Nplus$`, `$ZZ$`, `$QQ$`, `$CC$` (template helpers) |
| Subscripted function call | `f_n(x)` (parsed as function `f_n`!) | `f_n (x)` (put a space before `(`!) |
| Inline SVG embedding | `image.decode(...)` (removed in 0.13+) | Save to `figures/figX_Y.svg` and call `#image("../figures/figX_Y.svg", width: 38mm)` |
| Inline vs display math | `$ x = 1 $` inline | Inline: `$x = 1$` (no edge spaces); Display: `$ x = 1 $` (spaces inside `$`) |
| Integrals & differentials | `\int_a^b f(x) dx` | `integral_a^b f(x) dif x`, `integral.double_D`, `integral.triple_V`, `integral.cont_L`, `integral.surf_S` |
| Piecewise function | `\begin{cases}` | `cases(a\, & x > 0\,, b\, & x leq 0.)` |
| Matrix / determinant | `\begin{vmatrix}` | `mat(delim: "|", a, b; c, d)` |
| Vector operators | `\operatorname{div}` | `op("div")`, `op("rot")`, `op("grad")`, `bold(r)`, `bold(F)`, `bold(n)` |

## 2. Adaptive Writing Space Calibration

Never use one rigid height for every problem — match `space:` to real handwriting demand:

| Problem Type | Recommended `space:` |
| :--- | :--- |
| Short definition / quick 1-part calculation / simple true-false | `58mm`–`68mm` |
| Standard proof / 2–3 sub-parts / medium calculation | `75mm`–`92mm` |
| Substantial $\varepsilon$-$N$/$\varepsilon$-$\delta$/MVT/convergence/vector proof or 4–6 sub-parts | `96mm`–`118mm` |
| Long calculation list (8–36 sub-parts, e.g., integrals/derivatives/series) | Use `#prob-list(...)` with 2–3 items per row and `row-space: 62mm–72mm` |

> **Why `#prob-list` matters**: `#prob` uses `breakable: false` so a question stem is never separated from its writing space. Never put a 15-subpart problem into a single `#prob` (it would exceed page height or leave huge awkward gaps). Always use `#prob-list` for 8+ sub-part calculation lists!

## 3. Chapter File Skeleton (`chapters/ch01.typ`)

```typst
#import "../workbook_template.typ": *

#workbook-chapter("第一章　实数集与函数")

#ex-section("习题 1.1")

#prob(1, space: 64mm)[
  设 $a$ 为有理数，$x$ 为无理数。证明： \
  (1) $a + x$ 是无理数； #h(1.5em) (2) 当 $a != 0$ 时，$a x$ 是无理数。
]

#ext-divider()

#prob(7, space: 62mm)[
  设 $x > 0, b > 0, a != b$。证明 $(a + x)/(b + x)$ 介于 $1$ 与 $a/b$ 之间。
]

#prob-list(
  1,
  [求下列不定积分：],
  (
    ([(1) $integral x e^x dif x$；], [(2) $integral x^2 sin x dif x$；]),
    ([(3) $integral ln x dif x$；], [(4) $integral arctan x dif x$。]),
  ),
  row-space: 66mm,
)
```

## 4. Monochrome Vector Figures (`figures/*.svg`)

When an exercise requires an accompanying diagram (`图 X-Y`):
- Draw a crisp monochrome SVG (`#1a1a1a` axes/curves, `#666666` dashed guides, `serif` italic labels) and save under `figures/figX_Y.svg`.
- Place it cleanly beside the problem stem using a 2-column `#grid(columns: (1fr, auto), ...)` or centered beneath the stem, with a subtle `#text(size: 8.5pt, fill: muted)[图 X-Y]` caption.
