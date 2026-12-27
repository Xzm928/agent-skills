// Universal minimalist double-sided academic solution manual template (Typst)
// Suitable for: past exams, mock papers, question banks, workbooks, and textbook exercises.
// Design principles: crisp typography, zero superfluous decorations, strict odd-page (right-hand) unit starts.

#let cjk-serif = ("Noto Serif SC", "SimSun", "STSong", "Songti SC")
#let cjk-sans = ("Noto Sans SC", "SimHei", "Microsoft YaHei", "PingFang SC")
#let ink = rgb("#1a1a1a")
#let muted = rgb("#555555")
#let rule-color = rgb("#333333")
#let light-rule = rgb("#bbbbbb")

// Safe math shorthand helpers (NEVER use Typst's bar(x) for overbar — bar(x) renders |x|!)
#let xbar = $overline(x)$
#let ybar = $overline(y)$
#let Xbar = $overline(X)$
#let Ybar = $overline(Y)$
#let pbar = $overline(p)$
#let yhat = $hat(y)$
#let phat = $hat(p)$
#let bhat = $hat(beta)$
#let Abar = $overline(A)$
#let Bbar = $overline(B)$

// Check if current page starts a level-1 heading or TOC opener (suppress running header)
#let is-unit-start() = {
  let here-page = here().page()
  let h1s = query(heading.where(level: 1))
  let tocs = query(<toc-start>)
  h1s.any(h => h.location().page() == here-page) or tocs.any(t => t.location().page() == here-page)
}

// Get the active unit/chapter/paper title for right-hand running header
#let current-unit-title() = {
  let prev = query(selector(heading.where(level: 1)).before(here()))
  if prev.len() > 0 {
    prev.last().body
  } else {
    []
  }
}

// Check if current page is an intentionally blank verso page inserted before a right-hand unit start
#let is-blank-verso(cover-pages: 2) = {
  let p = here().page()
  if p <= cover-pages { return true }
  let markers = query(selector(<unit-end>).or(heading.where(level: 1)).before(here()))
  if markers.len() == 0 { return false }
  let last = markers.last()
  last.func() == metadata and last.value == "unit-end" and last.location().page() < p
}

// Main book setup rule
// Parameters:
//   book-title: string shown in PDF metadata and left-hand running headers
//   author: string for PDF metadata
//   has-cover: bool (default true; if true, cover=p.1 and blank verso=p.2 have no header/footer)
//   double-sided: bool (default true; inside/outside margins and alternating headers/footers)
#let book-setup(
  book-title: "试题解析",
  author: "试题解析编委会",
  has-cover: true,
  double-sided: true,
  doc,
) = {
  let cover-pages = if has-cover { if double-sided { 2 } else { 1 } } else { 0 }

  set document(title: book-title, author: author)

  set page(
    paper: "a4",
    margin: if double-sided {
      (inside: 25mm, outside: 20mm, top: 24mm, bottom: 23mm)
    } else {
      (x: 22mm, top: 24mm, bottom: 23mm)
    },
    binding: left,
    header-ascent: 28%,
    footer-descent: 30%,
    header: context {
      let p = here().page()
      if p <= cover-pages or is-blank-verso(cover-pages: cover-pages) or is-unit-start() {
        return
      }
      set text(font: cjk-serif, size: 8.5pt, fill: muted)
      if double-sided {
        if calc.odd(p) {
          align(right, current-unit-title())
        } else {
          align(left, book-title)
        }
      } else {
        align(right, current-unit-title())
      }
      v(-4pt)
      line(length: 100%, stroke: 0.4pt + light-rule)
    },
    footer: context {
      let p = here().page()
      if p <= cover-pages or is-blank-verso(cover-pages: cover-pages) { return }
      // If start-body() is used, suppress Arabic page numbers on frontmatter pages before <body-start>
      let bs = query(<body-start>)
      if bs.len() > 0 and p < bs.first().location().page() { return }
      set text(font: cjk-serif, size: 9pt, fill: muted)
      let disp = counter(page).display()
      if double-sided {
        if calc.odd(p) {
          align(right, disp)
        } else {
          align(left, disp)
        }
      } else {
        align(center, disp)
      }
    },
  )

  set text(
    font: cjk-serif,
    lang: "zh",
    region: "cn",
    size: 10pt,
    fill: ink,
    top-edge: "ascender",
  )

  set par(
    leading: 0.72em,
    spacing: 0.75em,
    justify: true,
    first-line-indent: 0em,
  )

  show heading.where(level: 1): it => {
    set text(font: cjk-sans, size: 15.5pt, weight: "bold", fill: ink)
    block(above: 0pt, below: 12pt, width: 100%)[
      #it.body
      #v(4pt)
      #line(length: 100%, stroke: 1pt + rule-color)
    ]
  }

  show heading.where(level: 2): it => {
    set text(font: cjk-sans, size: 11.5pt, weight: "bold", fill: ink)
    block(above: 14pt, below: 7pt, sticky: true)[#it.body]
  }

  show heading.where(level: 3): it => {
    set text(font: cjk-sans, size: 10.2pt, weight: "bold", fill: ink)
    block(above: 9pt, below: 4pt, sticky: true)[#it.body]
  }

  show math.equation.where(block: true): it => {
    block(above: 6pt, below: 6pt, width: 100%, align(center, it))
  }

  set list(indent: 1.2em, body-indent: 0.5em, spacing: 0.45em)
  set enum(indent: 1.2em, body-indent: 0.5em, spacing: 0.45em)

  // Refined Higher Education Press-style TOC (fine uniform dot leaders, crisp serif hierarchy)
  show outline.entry.where(level: 1): it => {
    block(above: 10pt, below: 3pt, sticky: true)[
      #link(it.element.location())[
        #grid(
          columns: (auto, 1fr, auto),
          column-gutter: 6pt,
          align: (left + bottom, bottom, right + bottom),
          text(font: cjk-serif, size: 10.6pt, weight: "bold", fill: ink)[#it.body()],
          box(width: 100%, clip: true)[#repeat(h(1.8pt) + text(font: cjk-serif, size: 8.5pt, weight: "regular", fill: rgb("#888888"))[.] + h(1.8pt))],
          text(font: cjk-serif, size: 10pt, weight: "regular", fill: ink)[#it.page()],
        )
      ]
    ]
  }
  show outline.entry.where(level: 2): it => {
    block(above: 4.2pt, below: 0pt, inset: (left: 2em))[
      #link(it.element.location())[
        #grid(
          columns: (auto, 1fr, auto),
          column-gutter: 6pt,
          align: (left + bottom, bottom, right + bottom),
          text(font: cjk-serif, size: 9.8pt, weight: "regular", fill: rgb("#262626"))[#it.body()],
          box(width: 100%, clip: true)[#repeat(h(1.8pt) + text(font: cjk-serif, size: 8.5pt, weight: "regular", fill: rgb("#888888"))[.] + h(1.8pt))],
          text(font: cjk-serif, size: 9.8pt, weight: "regular", fill: rgb("#262626"))[#it.page()],
        )
      ]
    ]
  }

  doc
}

// Cover page helper (Page 1, followed by blank verso Page 2 when double-sided is true)
#let make-cover(
  kicker: "学习辅导 · 习题与试卷精解",
  title: "试题解析",
  subtitle: none,
  refs: none,
  notes: (),
  double-sided: true,
) = {
  page(header: none, footer: none, margin: (x: 28mm, y: 28mm))[
    #v(28mm)
    #if kicker != none {
      text(font: cjk-sans, size: 10.5pt, fill: muted, tracking: 2pt)[#kicker]
      v(10pt)
    }
    #line(length: 100%, stroke: 1.5pt + rule-color)
    #v(16pt)
    #text(font: cjk-sans, size: 24pt, weight: "bold", tracking: 0.6pt)[#title]
    #if subtitle != none {
      v(8pt)
      text(font: cjk-sans, size: 17pt, weight: "bold")[#subtitle]
    }
    #v(16pt)
    #line(length: 100%, stroke: 0.6pt + rule-color)
    #if refs != none {
      v(18pt)
      text(size: 10.5pt, fill: muted)[#refs]
    }
    #v(1fr)
    #if notes.len() > 0 {
      block(width: 100%)[
        #line(length: 100%, stroke: 0.5pt + light-rule)
        #v(8pt)
        #text(font: cjk-sans, size: 10pt, weight: "bold")[编排与使用说明]
        #v(5pt)
        #set text(size: 9.2pt, fill: muted)
        #set par(leading: 0.78em, spacing: 0.45em)
        #for (idx, item) in notes.enumerate() [
          #(idx + 1). #item \
        ]
      ]
    }
    #v(8mm)
  ]
  if double-sided {
    page(header: none, footer: none)[]
  }
}

// Higher Education Press-style Table of Contents helper
// Right-aligned "目录" with crisp vertical accent bar, full-width rule, and uniform fine dot leaders.
#let make-toc(title: "目录", depth: 1) = {
  [#metadata("toc-start") <toc-start>]
  block(above: 12mm, below: 10mm, width: 100%)[
    #align(right)[
      #box(inset: (right: 8pt, top: 1pt, bottom: 2pt), stroke: (right: 2pt + ink))[
        #text(font: cjk-sans, size: 17pt, weight: "medium", tracking: 0.4em, fill: ink)[#title]
      ]
    ]
    #v(6pt)
    #line(length: 100%, stroke: 0.7pt + rule-color)
  ]
  outline(title: none, depth: depth, indent: 0em)
}

// Optional helper: transition from frontmatter (cover + TOC) to main body,
// resetting displayed Arabic page numbering to 1 on the first odd right-hand body page.
#let start-body(open-right: true) = {
  [#metadata("unit-end") <unit-end>]
  if open-right {
    pagebreak(to: "odd", weak: false)
  } else {
    pagebreak(weak: false)
  }
  [#metadata("body-start") <body-start>]
  counter(page).update(1)
}

// Non-outlined section heading inside a paper/chapter/unit (e.g., 一、单项选择题)
#let sec(title) = heading(level: 2, outlined: false, title)

// Start each paper / year / chapter / unit on a new right-hand (odd) page by default.
// Set open-right: false if the user explicitly overrides double-sided odd-page starts.
#let unit-chapter(unit-title, subtitle: none, open-right: true) = {
  [#metadata("unit-end") <unit-end>]
  if open-right {
    pagebreak(to: "odd", weak: true)
  } else {
    pagebreak(weak: true)
  }
  heading(level: 1, unit-title)
  if subtitle != none {
    block(above: -6pt, below: 10pt)[
      #text(size: 9pt, fill: muted)[#subtitle]
    ]
  }
}

// Backward-compatible alias for multi-year exam collections
#let year-chapter(year-title, subtitle: none, open-right: true) = {
  unit-chapter(year-title, subtitle: subtitle, open-right: open-right)
}

// Three-line academic table (booktabs style)
#let book-table(columns: auto, align: auto, header: (), ..rows) = {
  set text(size: 9pt)
  block(above: 6pt, below: 8pt, width: 100%)[
    #std.align(center)[
      #table(
        columns: columns,
        align: if align == auto { center } else { align },
        stroke: none,
        inset: (x: 6pt, y: 4.5pt),
        table.hline(stroke: 1pt + rule-color),
        table.header(..header.map(h => strong(h))),
        table.hline(stroke: 0.5pt + rule-color),
        ..rows,
        table.hline(stroke: 1pt + rule-color),
      )
    ]
  ]
}

// Compact objective answer summary block at the start of each paper / chapter / unit
// groups: array of (label, pairs), where pairs is array of (qnum, ans)
#let answer-summary(groups, title: "选择题与客观题答案汇总") = {
  heading(level: 2, outlined: false)[#title]
  for g in groups {
    let label = g.at(0)
    let pairs = g.at(1)
    let per-row = 10
    let nrows = calc.ceil(pairs.len() / per-row)
    block(above: 3pt, below: 7pt, breakable: false)[
      #text(font: cjk-sans, size: 9.5pt, weight: "bold")[#label]
      #v(3pt)
      #set text(size: 9pt)
      #let cols = if pairs.len() <= 5 { pairs.len() } else { calc.min(per-row, pairs.len()) }
      #let all-cells = ()
      #for r in range(nrows) {
        let start = r * per-row
        let end = calc.min(start + per-row, pairs.len())
        let slice = pairs.slice(start, end)
        let qcells = slice.map(p => text(fill: muted)[#p.at(0)])
        let acells = slice.map(p => strong[#p.at(1)])
        while qcells.len() < cols {
          qcells.push([])
          acells.push([])
        }
        all-cells += qcells + acells
      }
      #table(
        columns: (1fr,) * cols,
        align: center,
        stroke: (x, y) => (
          top: if y == 0 { 0.8pt + rule-color } else if calc.even(y) { 0.5pt + rule-color } else { 0.35pt + light-rule },
          bottom: if y == nrows * 2 - 1 { 0.8pt + rule-color } else { none },
          left: none,
          right: none,
        ),
        inset: (x: 3pt, y: 3.5pt),
        ..all-cells,
      )
    ]
  }
}

// Clean question-and-answer block helper
#let qa(num, ans: none, body) = {
  block(above: 5pt, below: 6pt)[
    #strong[#num]
    #if ans != none [ 【答案】#strong[#ans] \ ]
    #body
  ]
}

// Subtle left-rule note block (source typos, alternate conventions, textbook cross-references)
#let note(body) = {
  block(
    above: 4pt,
    below: 5pt,
    inset: (left: 8pt, top: 2pt, bottom: 2pt),
    stroke: (left: 1.2pt + light-rule),
  )[
    #text(size: 9pt, fill: muted)[#body]
  ]
}
