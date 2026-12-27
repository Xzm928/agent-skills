// Universal Minimalist Double-Sided Exercise Workbook Template (Typst 0.15+)
// Suitable for: textbook exercises, past exams, mock papers, question banks, and practice workbooks.
// Features:
//   - Clean minimalist cover (optional edition line, no boilerplate blocks)
//   - Higher Education Press-style TOC (right-aligned header + vertical bar, serif hierarchy, fine uniform dot leaders)
//   - Body-only Arabic page numbering starting at 1 via #start-body()
//   - Strict right-hand (odd) physical page starts per chapter/unit with blank headerless/footerless verso pages
//   - Generous adaptive pure-white writing space with NO dividing lines between problems
//   - Subtle mastery checkboxes, breakable multi-part #prob-list, #ext-divider(), and #ref-note()

#let cjk-serif = ("Noto Serif SC", "SimSun", "STSong", "Songti SC")
#let cjk-sans = ("Noto Sans SC", "SimHei", "Microsoft YaHei", "PingFang SC")
#let ink = rgb("#1a1a1a")
#let muted = rgb("#595959")
#let rule-color = rgb("#2b2b2b")
#let light-rule = rgb("#c8c8c8")

// Standard math shorthands (upright bold number sets + slanted <=/>= per Chinese academic typography)
#let RR = $bold(upright(R))$
#let Nplus = $bold(upright(N))_+$
#let ZZ = $bold(upright(Z))$
#let QQ = $bold(upright(Q))$
#let CC = $bold(upright(C))$
#let leq = $lt.eq.slant$
#let geq = $gt.eq.slant$
#let sgn = math.op("sgn")
#let lg = math.op("lg")

#let is-opener-page() = {
  let p = here().page()
  let h1s = query(heading.where(level: 1))
  let tocs = query(<toc-start>)
  h1s.any(h => h.location().page() == p) or tocs.any(t => t.location().page() == p)
}

#let current-chapter-title() = {
  let prev = query(selector(heading.where(level: 1)).before(here()))
  if prev.len() > 0 { prev.last().body } else { [] }
}

#let is-blank-verso(cover-pages: 2) = {
  let p = here().page()
  if p <= cover-pages { return true }
  let markers = query(selector(<chapter-end>).or(heading.where(level: 1)).before(here()))
  if markers.len() == 0 { return false }
  let last = markers.last()
  last.func() == metadata and last.value == "chapter-end" and last.location().page() < p
}

#let workbook-setup(
  book-title: "课后习题做题本",
  has-cover: true,
  double-sided: true,
  doc,
) = {
  let cover-pages = if has-cover { if double-sided { 2 } else { 1 } } else { 0 }

  set document(title: book-title)

  set page(
    paper: "a4",
    margin: if double-sided {
      (inside: 24mm, outside: 18mm, top: 22mm, bottom: 21mm)
    } else {
      (x: 21mm, top: 22mm, bottom: 21mm)
    },
    binding: left,
    header-ascent: 28%,
    footer-descent: 30%,
    header: context {
      let p = here().page()
      if p <= cover-pages or is-blank-verso(cover-pages: cover-pages) or is-opener-page() {
        return
      }
      set text(font: cjk-serif, size: 8.5pt, fill: muted)
      if double-sided {
        if calc.odd(p) {
          align(right, current-chapter-title())
        } else {
          align(left, book-title)
        }
      } else {
        align(right, current-chapter-title())
      }
      v(-4pt)
      line(length: 100%, stroke: 0.4pt + light-rule)
    },
    footer: context {
      let p = here().page()
      if p <= cover-pages or is-blank-verso(cover-pages: cover-pages) { return }
      // If #start-body() is called, suppress Arabic page numbers on frontmatter pages before body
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
    size: 10.2pt,
    fill: ink,
    top-edge: "ascender",
  )

  set par(
    leading: 0.72em,
    spacing: 0.55em,
    justify: true,
  )

  // Chapter heading (Level 1)
  show heading.where(level: 1): it => {
    set text(font: cjk-sans, size: 16pt, weight: "bold", fill: ink)
    block(above: 0pt, below: 10pt, width: 100%)[
      #it.body
      #v(4pt)
      #line(length: 100%, stroke: 1.1pt + rule-color)
    ]
  }

  // Exercise section heading (Level 2, e.g. 习题 1.1 / 第一章总练习题)
  show heading.where(level: 2): it => {
    set text(font: cjk-sans, size: 11.8pt, weight: "bold", fill: ink)
    block(above: 12pt, below: 8pt, sticky: true, width: 100%)[
      #box(inset: (bottom: 3pt), stroke: (bottom: 0.6pt + rule-color))[#it.body]
    ]
  }

  show math.equation.where(block: true): it => {
    block(above: 5pt, below: 5pt, width: 100%, align(center, it))
  }

  // Higher Education Press-style two-level TOC (fine uniform dot leaders, crisp serif hierarchy)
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

// Clean minimalist cover page (no textbook-basis or boilerplate explanation blocks)
#let make-clean-cover(
  kicker: "经典教材配套练习 · 极简做题本",
  title: "",
  subtitle: "课后习题与总练习题做题本",
  edition: none,
  double-sided: true,
) = {
  page(header: none, footer: none, margin: (x: 28mm, y: 28mm))[
    #v(58mm)
    #if kicker != none {
      text(font: cjk-sans, size: 10.5pt, fill: muted, tracking: 2pt)[#kicker]
      v(12pt)
    }
    #line(length: 100%, stroke: 1.5pt + rule-color)
    #v(20pt)
    #text(font: cjk-sans, size: 26pt, weight: "bold", tracking: 0.8pt)[#title]
    #if subtitle != none {
      v(10pt)
      text(font: cjk-sans, size: 18pt, weight: "bold", fill: rgb("#333333"))[#subtitle]
    }
    #v(20pt)
    #line(length: 100%, stroke: 0.6pt + rule-color)
    #if edition != none {
      v(16pt)
      text(font: cjk-serif, size: 11.5pt, fill: muted, tracking: 1pt)[#edition]
    }
    #v(1fr)
  ]
  if double-sided {
    page(header: none, footer: none)[]
  }
}

// Higher Education Press-style TOC (right-aligned header with vertical bar & rule)
#let make-hep-toc(title: "目录", depth: 2) = {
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

// Transition from frontmatter (cover + TOC) to main body, resetting displayed page number to 1
#let start-body(open-right: true) = {
  [#metadata("chapter-end") <chapter-end>]
  if open-right {
    pagebreak(to: "odd", weak: false)
  } else {
    pagebreak(weak: false)
  }
  [#metadata("body-start") <body-start>]
  counter(page).update(1)
}

// Start each chapter/unit on a new right-hand (odd) physical page by default (no problem-count subtitle)
#let workbook-chapter(title, open-right: true) = {
  [#metadata("chapter-end") <chapter-end>]
  if open-right {
    pagebreak(to: "odd", weak: true)
  } else {
    pagebreak(weak: true)
  }
  heading(level: 1, title)
}

// Exercise section heading (appears in TOC as level 2)
#let ex-section(title, new-page: false) = {
  if new-page { pagebreak(weak: true) }
  heading(level: 2, title)
}

// Difficulty divider (separates basic exercises above from extension exercises below)
#let ext-divider(label: "拓展提高") = {
  block(above: 6pt, below: 8pt, sticky: true, width: 100%)[
    #grid(
      columns: (1fr, auto, 1fr),
      align: horizon,
      gutter: 8pt,
      line(length: 100%, stroke: 0.45pt + light-rule),
      text(font: cjk-sans, size: 8.5pt, fill: muted, tracking: 1.5pt)[#label],
      line(length: 100%, stroke: 0.45pt + light-rule),
    )
  ]
}

// Single problem block with generous adaptive blank writing space and subtle top-right checkboxes
// Strictly NO dividing lines between problems.
#let prob(num, space: 66mm, checkboxes: true, body) = {
  block(
    above: 6pt,
    below: 6pt,
    width: 100%,
    breakable: false,
  )[
    #grid(
      columns: if checkboxes { (auto, 1fr, auto) } else { (auto, 1fr) },
      column-gutter: 5pt,
      align: top,
      strong[#num.],
      body,
      ..if checkboxes {
        (box(baseline: 1pt)[
          #box(width: 7pt, height: 7pt, stroke: 0.5pt + rgb("#999999"))
          #h(2pt)
          #box(width: 7pt, height: 7pt, stroke: 0.5pt + rgb("#999999"))
        ],)
      } else { () },
    )
    #v(space)
  ]
}

// Breakable multi-part problem helper for long calculation lists (e.g. 8-36 integrals/derivatives/series)
// Usage:
//   #prob-list(1, [求下列不定积分：], (
//     ([ (1) $...$ ], [ (2) $...$ ]),
//     ([ (3) $...$ ], [ (4) $...$ ]),
//   ), row-space: 64mm)
#let prob-list(num, stem, rows, row-space: 64mm, checkboxes: true) = {
  block(above: 6pt, below: 4pt, sticky: true, width: 100%)[
    #grid(
      columns: if checkboxes { (auto, 1fr, auto) } else { (auto, 1fr) },
      column-gutter: 5pt,
      align: top,
      strong[#num.],
      stem,
      ..if checkboxes {
        (box(baseline: 1pt)[
          #box(width: 7pt, height: 7pt, stroke: 0.5pt + rgb("#999999"))
          #h(2pt)
          #box(width: 7pt, height: 7pt, stroke: 0.5pt + rgb("#999999"))
        ],)
      } else { () },
    )
  ]
  for r in rows {
    let ncols = r.len()
    block(above: 2pt, below: 4pt, breakable: false, width: 100%, inset: (left: 1.4em))[
      #grid(
        columns: (1fr,) * ncols,
        column-gutter: 12pt,
        align: top,
        ..r,
      )
      #v(row-space)
    ]
  }
}

// Inline editorial clarification when a textbook problem references an earlier numbered equation/theorem
#let ref-note(body) = {
  text(size: 9pt, fill: muted)[（注：#body）]
}
