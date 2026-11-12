// Apply to the document body after Quarto's article defaults.
#let tvs-style = json("../editorial.json")
// Components are scoped, so their paragraph rules cannot leak into the body.
#let tvs-preliminary(body) = block(above: 0pt, below: tvs-style.outer_gap_pt * 1pt)[
  #set par(first-line-indent: 0pt, spacing: tvs-style.caption_gap_pt * 1pt)
  #body
]
#let tvs-formal(body) = block(above: tvs-style.outer_gap_pt * 1pt, below: tvs-style.outer_gap_pt * 1pt, breakable: true)[
  #set par(first-line-indent: 0pt)
  #body
]
#let tvs-bibliography(body) = {
  set text(size: tvs-style.bibliography_pt * 1pt)
  set par(leading: (tvs-style.bibliography_baseline_pt - tvs-style.bibliography_pt) * 1pt, first-line-indent: 0pt, hanging-indent: tvs-style.bibliography_label_cm * 1cm,
    spacing: 0pt, justify: false)
  show regex("\\[\\d+\\]"): it => box(width: tvs-style.bibliography_label_cm * 1cm, it)
  block(above: tvs-style.outer_gap_pt * 1pt, below: tvs-style.outer_gap_pt * 1pt, body)
}
#let tvs-reference-entry(body) = {
  set text(size: tvs-style.bibliography_pt * 1pt)
  set par(leading: (tvs-style.bibliography_baseline_pt - tvs-style.bibliography_pt) * 1pt,
    first-line-indent: 0pt, hanging-indent: tvs-style.bibliography_label_cm * 1cm,
    spacing: 0pt, justify: false)
  show regex("\\[\\d+\\]"): it => box(width: tvs-style.bibliography_label_cm * 1cm, it)
  block(above: (tvs-style.bibliography_baseline_pt - tvs-style.bibliography_pt + tvs-style.bibliography_gap_pt) * 1pt,
    below: 0pt, breakable: true, layout(size => {
      let entry = measure(block(width: size.width, body))
      let page-body-height = 792pt - (tvs-style.margin_top_cm + tvs-style.margin_bottom_cm) * 1cm
      block(breakable: entry.height > page-body-height, body)
    }))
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
        block(above: 0pt, below: tvs-style.caption_gap_pt * 1pt)[
          #text(size: tvs-style.caption_pt * 1pt)[#ref(reference, supplement: [Tabla]) (continuación)]
        ]
      }
    ]
    [#table(..fields, table.header(continuation, ..header.children), ..children.slice(1)) <tvs-table-layout>]
  }
  body
}
#let tvs-cover-title(title, subtitle, long: false, integrated: false) = {
  let size = if integrated { tvs-style.opening_title_pt } else if long { tvs-style.cover_long_title_pt } else { tvs-style.cover_title_pt }
  let baseline = if integrated { tvs-style.opening_title_baseline_pt } else if long { tvs-style.cover_long_title_baseline_pt } else { tvs-style.cover_title_baseline_pt }
  block(above: 0pt, below: tvs-style.cover_after_pt * 1pt)[
    #set par(justify: false, first-line-indent: 0pt, spacing: 0pt)
    #block(above: 0pt, below: tvs-style.outer_gap_pt * 1pt)[
      #set text(size: size * 1pt, weight: "bold", top-edge: 0.8em, bottom-edge: -0.2em)
      #set par(leading: (baseline - size) * 1pt)
      #title
    ]
    #if subtitle != "" { block(above: 0pt, below: 0pt)[
      #set text(size: tvs-style.cover_subtitle_pt * 1pt, style: "italic", top-edge: 0.8em, bottom-edge: -0.2em)
      #set par(leading: (tvs-style.cover_subtitle_baseline_pt - tvs-style.cover_subtitle_pt) * 1pt)
      #subtitle
    ] }
  ]
}
#let tvs-researchers(people, font: tvs-style.aux_font) = if people.len() > 0 {
  block(above: 0pt, below: tvs-style.researchers_after_pt * 1pt)[
    #set text(font: font, size: tvs-style.body_pt * 1pt, top-edge: 0.8em, bottom-edge: -0.2em)
    #set par(leading: (tvs-style.baseline_pt - tvs-style.body_pt) * 1pt, first-line-indent: 0pt, justify: false)
    #block(above: 0pt, below: tvs-style.person_gap_pt * 1pt)[Investigadores y contribuciones]
    #for person in people {
      block(above: 0pt, below: tvs-style.person_gap_pt * 1pt, breakable: false)[
        #text(weight: "bold", person.name) #linebreak()
        #person.contribution
      ]
    }
  ]
}

#let tvs-compose(body) = {
  set text(size: tvs-style.body_pt * 1pt, top-edge: 0.8em, bottom-edge: -0.2em)
  set par(leading: (tvs-style.baseline_pt - tvs-style.body_pt) * 1pt,
    spacing: 0pt, justify: true, first-line-indent: tvs-style.indent_cm * 1cm)
  show figure: set block(above: tvs-style.outer_gap_pt * 1pt,
    below: tvs-style.outer_gap_pt * 1pt)
  show figure.where(kind: "quarto-float-tbl"): set block(breakable: true)
  show figure.where(kind: "quarto-float-tbl"): set align(left)
  set figure(gap: tvs-style.caption_gap_pt * 1pt)
  show figure.caption: set text(size: tvs-style.caption_pt * 1pt)
  show math.equation.where(block: true): set block(above: tvs-style.equation_gap_pt * 1pt, below: tvs-style.equation_gap_pt * 1pt)
  show heading.where(level: 3): set par(leading: tvs-style.heading3_after_pt * 1pt)
  show figure.caption: set par(leading: (tvs-style.caption_baseline_pt - tvs-style.caption_pt) * 1pt, first-line-indent: 0pt, spacing: 0pt)
  set table(inset: (x: tvs-style.table_inset_x_pt * 1pt, y: tvs-style.table_inset_y_pt * 1pt), stroke: (x: none, y: none), align: left + top)
  show table.header: set text(weight: "bold")
  show table: set text(size: tvs-style.table_pt * 1pt)
  show table: set par(leading: (tvs-style.table_baseline_pt - tvs-style.table_pt) * 1pt, first-line-indent: 0pt, justify: false)
  show block: it => {
    if it.has("label") and str(it.label).starts-with("ref-") {
      tvs-reference-entry(it.body)
    } else if it.has("label") and it.label == <refs> {
      tvs-bibliography(it.body)
    } else { it }
  }
  body
}

