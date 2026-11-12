// Apply to the document body after Quarto's article defaults.
#let tvs-style = json("../editorial.json")
#let tvs-compose(body) = {
  set text(size: tvs-style.body_pt * 1pt, top-edge: 0.8em, bottom-edge: -0.2em)
  set par(leading: (tvs-style.baseline_pt - tvs-style.body_pt) * 1pt,
    spacing: 0pt, justify: true, first-line-indent: 0.5cm)
  show figure: set block(above: tvs-style.outer_gap_pt * 1pt,
    below: tvs-style.outer_gap_pt * 1pt)
  show figure.where(kind: "quarto-float-tbl"): set block(breakable: true)
  show figure.where(kind: "quarto-float-tbl"): set align(left)
  set figure(gap: tvs-style.caption_gap_pt * 1pt)
  show figure.caption: set text(size: 9.5pt)
  show heading.where(level: 3): set par(leading: 3pt)
  show figure.caption: set par(leading: 2.5pt, first-line-indent: 0pt, spacing: 0pt)
  set table(inset: (x: 6pt, y: 3pt), stroke: (x: none, y: none), align: left + top)
  show table.header: set text(weight: "bold")
  show table: set text(size: 10pt)
  show table: set par(leading: 2.5pt, first-line-indent: 0pt, justify: false)
  body
}

// Components are scoped, so their paragraph rules cannot leak into the body.
#let tvs-preliminary(body) = block(above: 0pt, below: 12pt)[
  #set par(first-line-indent: 0pt, spacing: 6pt)
  #body
]
#let tvs-formal(body) = block(above: 12pt, below: 12pt, breakable: true)[
  #set par(first-line-indent: 0pt)
  #body
]
#let tvs-bibliography(body) = {
  set text(size: 10.5pt)
  set par(leading: 3pt, first-line-indent: 0pt, hanging-indent: 0.5cm,
    spacing: 0pt, justify: false)
  show block: it => {
    if it.has("label") and str(it.label).starts-with("ref-") {
      // Separate blocks omit paragraph leading: restore 3pt leading + 3pt gap.
      block(above: 6pt, below: 0pt, breakable: false, it.body)
    } else { it }
  }
  show regex("\\[\\d+\\]"): it => box(width: 0.5cm, it)
  block(above: 12pt, below: 12pt, body)
}
#let tvs-continued(reference, body, keep: false) = {
  show figure.where(kind: "quarto-float-tbl"): set block(breakable: not keep)
  show table: it => {
    if it.has("label") and it.label == <tvs-table-layout> { return it }
    let fields = it.fields()
    let children = fields.remove("children")
    let header = children.first()
    let columns = header.children.len()
    let continuation = table.cell(colspan: columns, inset: 0pt, align: left)[
      #context if here().page() > locate(reference).page() {
        block(above: 0pt, below: 6pt)[
          #text(size: 9.5pt)[#ref(reference, supplement: [Tabla]) (continuación)]
        ]
      }
    ]
    [#table(..fields, table.header(continuation, ..header.children), ..children.slice(1)) <tvs-table-layout>]
  }
  body
}
#let tvs-cover-title(title, subtitle) = block(above: 0pt, below: 30pt)[
  #set par(justify: false, first-line-indent: 0pt, spacing: 0pt)
  #block(above: 0pt, below: 12pt)[
    #set text(font: "Michelangelus", size: 38pt, weight: "bold", top-edge: 0.8em, bottom-edge: -0.2em)
    #set par(leading: 4pt)
    #title
  ]
  #block(above: 0pt, below: 0pt)[
    #set text(font: "Michelangelus", size: 15pt, style: "italic", top-edge: 0.8em, bottom-edge: -0.2em)
    #set par(leading: 4pt)
    #subtitle
  ]
]
#let tvs-researchers(people) = block(above: 0pt, below: 24pt)[
  #set text(font: "Courier Prime", size: 11pt, top-edge: 0.8em, bottom-edge: -0.2em)
  #set par(leading: 4pt, first-line-indent: 0pt, justify: false)
  #block(above: 0pt, below: 9pt)[Investigadores y contribuciones]
  #for person in people {
    block(above: 0pt, below: 9pt, breakable: false)[
      #text(weight: "bold", person.name) #linebreak()
      #person.contribution
    ]
  }
]
