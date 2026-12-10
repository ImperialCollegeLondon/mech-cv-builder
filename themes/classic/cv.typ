// Theme "classic": navy headings with a rule underneath, Lato font.
// PDF layout. To make your own theme, copy this whole folder (see the builder README).
// $$body$$ below is where your CV goes.

#let accent = rgb("#1f3a5f")
#let muted = luma(90)

#let horizontalrule = line(length: 100%, stroke: 0.4pt + luma(170))
#set table(inset: 6pt, stroke: none)

#set document(title: "$pagetitle$")
#set page(paper: "a4", margin: (x: 1.8cm, y: 1.6cm))
#set text(font: ("Lato", "Liberation Sans", "DejaVu Sans"), size: 10pt, lang: "en", region: "gb")
#set par(leading: 0.6em, spacing: 0.8em)
#set list(indent: 0.2em, body-indent: 0.5em, spacing: 0.55em)
#set image(width: 40%)
#show link: set text(fill: accent)

// # Your name
#show heading.where(level: 1): it => block(below: 0.8em,
  text(size: 24pt, weight: "bold", fill: accent, it.body))

// ## Section
#show heading.where(level: 2): it => block(above: 1.4em, below: 0.7em, sticky: true)[
  #text(size: 10.5pt, weight: "bold", fill: accent, tracking: 0.08em, upper(it.body))
  #v(-0.6em)
  #line(length: 100%, stroke: 0.7pt + accent)
]

// ### Entry without dates
#show heading.where(level: 3): it => block(above: 1em, below: 0.5em, sticky: true,
  text(weight: "bold", it.body))

// ### Entry, followed by a line of *dates*
#let entry(title, date) = block(above: 1em, below: 0.7em, sticky: true,
  grid(columns: (1fr, auto), column-gutter: 1em,
    text(weight: "bold", title), text(fill: muted, date)))

$body$
