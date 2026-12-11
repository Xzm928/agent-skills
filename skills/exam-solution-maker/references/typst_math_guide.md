# Typst Math, Table & Diagram Reference Guide (`exam-solution-maker`)

Consult this guide when authoring `chapters/*.typ` files to avoid subtle Typst syntax traps.

## 1. Critical Math Syntax Differences from LaTeX

| Concept | WRONG in Typst | CORRECT in Typst |
| :--- | :--- | :--- |
| Sample mean / complement ($\bar{x}, \bar{A}$) | `bar(x)` (renders `|x|`!) | `overline(x)`, `overline(X)`, `overline(A)` (or helpers `#xbar`, `#Xbar`, `#Abar`) |
| Estimator hat ($\hat{y}, \hat{\beta}_1$) | `\hat{y}` | `hat(y)`, `hat(beta)_1` (or `#yhat`, `#bhat _1`) |
| Inline math vs Display math | `$ x = 1 $` inline | Inline: `$x = 1$` (NO spaces inside `$`); Display: `$ x = 1 $` (SPACES inside `$`) |
| Multi-char subscript/superscript | `x_10`, `e^-x` | `x_(10)`, `e^(-x)`, `sum_(i=1)^n` |
| Fraction | `\frac{a}{b}` | `a/b` or `(a + b)/(c + d)` |
| Binomial coefficient | `\binom{n}{k}` | `binom(n, k)` |
| Expectation / Variance / Probability | `E(X)` italic or `\mathrm{Var}` | `E(X)`, `D(X)`, `"Var"(X)`, `P(A | B)` |
| Differential `dx` | `dx` | `dif x` (upright `d`) |
| Approximation / inequality | `\approx`, `\le`, `\ge`, `\ne` | `approx`, `<=`, `>=`, `!=` |
| Greek letters | `\alpha`, `\beta`, `\sigma`, `\mu` | `alpha`, `beta`, `sigma`, `mu`, `chi^2`, `Phi` |
| Piecewise function | `\begin{cases}` | `cases(a & x > 0, b & x <= 0)` |
| Matrix / determinant | `\begin{pmatrix}` | `mat(1, 2; 3, 4)` (or `mat(delim: "|", a, b; c, d)`) |
| Text inside math | `\text{元}` | `"元"` (straight double quotes inside `$ ... $`) |

## 2. Escaping Prose Characters

Outside math mode, the following characters have special meaning in Typst and must be escaped with `\` or wrapped in `$ ... $`:
- Inequalities & angle brackets: write `$p < 0.05$` instead of bare `p < 0.05`.
- Asterisks in prose: `*bold*` makes text bold; for literal multiplication or significance stars like `**`, write `\*\*` or `$0.471^(**)$`.
- Hash & dollar: escape literal `#` as `\#`, literal `$` as `\$`.
- Underscores: `_italic_` italicizes; wrap identifiers like `$X_1$` in math or backticks.

## 3. Chapter File Skeleton (`chapters/01_unit.typ`)

Every chapter file is standalone-importable so it can be `#include`d cleanly in `main.typ`:

```typst
#import "../template.typ": *

#unit-chapter("第一章　绪论与基本概念")

#answer-summary((
  ("一、单项选择题（10题）", (
    ("1","A"),("2","B"),("3","C"),("4","D"),("5","A"),
    ("6","B"),("7","C"),("8","D"),("9","A"),("10","B"),
  )),
  ("二、判断题（5题）", (
    ("1","T"),("2","F"),("3","T"),("4","F"),("5","T"),
  )),
))

#sec("一、单项选择题")
#qa("1.", ans: "A")[
  解析内容写在这里……
]

#sec("三、计算题")
#qa("1.")[
  由样本均值公式：
  $ overline(x) = 1/n sum_(i=1)^n x_i = 12.50 $
  #book-table(
    columns: (auto, auto, auto, auto),
    header: ([方差来源], [SS], [df], [MS]),
    [组间], [12.34], [2], [6.17],
    [组内], [45.66], [15], [3.04],
  )
  #note[注：原题表格某处印刷有误，此处按精确值计算并保留两位小数。]
]
```

## 4. Minimalist Vector Diagrams (Monochrome Only)

When a question requires drawing a diagram (e.g., boxplot, stem-and-leaf plot, normal/t-distribution rejection region, geometry sketch):
- Keep styling strictly monochrome (`#1a1a1a` lines, `#e5e5e5` subtle shading, no rainbow colors).
- For simple schematic plots (distribution curves, rejection regions), embed a crisp monochrome SVG via `#image.decode("<svg ...>...</svg>", width: 72%)` or pure Typst boxes/lines inside `#align(center)[...]`.
- For stem-and-leaf plots, use a compact two-column table with a single vertical divider between stem and leaf columns and monospace digits for alignment.
