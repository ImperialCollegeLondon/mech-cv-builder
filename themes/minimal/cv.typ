// Theme "minimal": black and grey, no colour, Open Sans font, lots of white space.
// PDF layout. To make your own theme, copy this whole folder (see the builder README).
// $$body$$ below is where your CV goes.

#let muted = luma(105)

#let horizontalrule = line(length: 100%, stroke: 0.4pt + luma(200))
#set table(inset: 6pt, stroke: none)

#set document(title: "$pagetitle$")
#set page(paper: "a4", margin: (x: 2cm, y: 1.8cm))
#set text(font: ("Open Sans", "Liberation Sans", "DejaVu Sans"), size: 9.5pt, lang: "en", region: "gb")
#set par(leading: 0.65em, spacing: 0.85em)
#set list(marker: [–], indent: 0em, body-indent: 0.6em, spacing: 0.55em)
#set image(width: 40%)
#show link: it => underline(stroke: 0.4pt + luma(160), offset: 2pt, it)

// # Your name
#show heading.where(level: 1): it => block(below: 0.9em,
  text(size: 22pt, weight: "regular", tracking: 0.01em, it.body))

// ## Section
#show heading.where(level: 2): it => block(above: 1.6em, below: 0.8em, sticky: true,
  text(size: 8.5pt, weight: "bold", fill: muted, tracking: 0.18em, upper(it.body)))

// ### Entry without dates
#show heading.where(level: 3): it => block(above: 1em, below: 0.45em, sticky: true,
  text(weight: "bold", it.body))

// ### Entry, followed by a line of *dates*
#let entry(title, date) = block(above: 1em, below: 0.45em, sticky: true,
  grid(columns: (1fr, auto), column-gutter: 1em,
    text(weight: "bold", title),
    text(fill: muted, size: 9pt, { show emph: it => it.body; date })))

$body$
