// Theme "modern": teal accent bars, Inter font, dates in colour.
// PDF layout. To make your own theme, copy this whole folder (see the builder README).
// $$body$$ below is where your CV goes.

#let accent = rgb("#0f6e6e")
#let muted = luma(95)

#let horizontalrule = line(length: 100%, stroke: 0.4pt + luma(190))
#set table(inset: 6pt, stroke: none)

#set document(title: "$pagetitle$")
#set page(paper: "a4", margin: (x: 1.7cm, y: 1.5cm))
#set text(font: ("Inter", "Liberation Sans", "DejaVu Sans"), size: 9.5pt, lang: "en", region: "gb")
#set par(leading: 0.62em, spacing: 0.8em)
#set list(marker: text(fill: accent, sym.bullet), indent: 0.2em, body-indent: 0.5em, spacing: 0.55em)
#set image(width: 40%)
#show link: set text(fill: accent)

// # Your name
#show heading.where(level: 1): it => block(below: 0.9em,
  text(size: 26pt, weight: "bold", tracking: -0.02em, it.body))

// ## Section
#show heading.where(level: 2): it => block(above: 1.5em, below: 0.75em, sticky: true,
  stack(dir: ltr, spacing: 0.55em,
    rect(width: 3pt, height: 1em, fill: accent),
    text(size: 11.5pt, weight: "bold", fill: accent, it.body)))

// ### Entry without dates
#show heading.where(level: 3): it => block(above: 1em, below: 0.45em, sticky: true,
  text(weight: "semibold", size: 10pt, it.body))

// ### Entry, followed by a line of *dates*
#let entry(title, date) = block(above: 1em, below: 0.45em, sticky: true,
  grid(columns: (1fr, auto), column-gutter: 1em,
    text(weight: "semibold", size: 10pt, title),
    text(fill: accent, size: 9pt, { show emph: it => it.body; date })))

$body$
