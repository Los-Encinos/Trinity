// Shared identity. Only publication content belongs in publication.json.
#import "composition.typ": *
#let tvs-font(profile) = if profile == "autoral" { tvs-style.body_font } else { tvs-style.base_font }
#let tvs-folio(pattern: "1") = context align(right,
  text(font: tvs-style.nav_font, size: tvs-style.nav_pt * 1pt, counter(page).display(pattern)))
#let tvs-head(meta, cover: false) = block(height: tvs-style.header_reserve_pt * 1pt)[
  #grid(columns: (1fr, tvs-style.logo_cm * 1cm), align: (left + top, right + top),
    if cover {
      text(font: tvs-style.aux_font, size: tvs-style.cover_classification_pt * 1pt)[
        #set par(leading: (tvs-style.cover_aux_baseline_pt - tvs-style.cover_classification_pt) * 1pt)
        #meta.at("classification", default: "") #linebreak()
        #text(size: tvs-style.cover_description_pt * 1pt, meta.at("description", default: ""))
      ]
    } else {
      text(font: tvs-style.nav_font, size: tvs-style.nav_pt * 1pt, meta.at("short_title", default: meta.title))
    },
    image("../assets/logo.png", width: tvs-style.logo_cm * 1cm))
  #v(tvs-style.header_rule_gap_pt * 1pt)
  #line(length: 100%, stroke: tvs-style.header_rule_pt * 1pt)
]
#let tvs-identity(body) = {
  let meta = json("../publication.json")
  let profile = meta.at("profile", default: "base")
  set text(font: tvs-font(profile), fill: rgb(tvs-style.ink), size: tvs-style.body_pt * 1pt, lang: "es")
  show math.equation: it => {
    if profile == "autoral" { text(font: tvs-style.math_font, it) } else { it }
  }
  set page(paper: "us-letter",
    margin: (top: (if profile == "autoral" { tvs-style.margin_top_cm } else { tvs-style.base_margin_top_cm }) * 1cm,
      bottom: tvs-style.margin_bottom_cm * 1cm, left: tvs-style.margin_side_cm * 1cm, right: tvs-style.margin_side_cm * 1cm),
    header-ascent: tvs-style.header_gap_pt * 1pt,
    header: if profile == "autoral" { tvs-head(meta) } else { none },
    footer: if profile == "autoral" { tvs-folio() } else { none })
  let heading-style(level, it) = {
    let size = tvs-style.at("heading" + str(level) + "_pt")
    let before = tvs-style.at("heading" + str(level) + "_before_pt")
    let after = tvs-style.at("heading" + str(level) + "_after_pt")
    v(before * 1pt, weak: true)
    block(above: 0pt, below: after * 1pt, sticky: true)[
      #text(size: size * 1pt, weight: "bold", style: if level == 3 { "italic" } else { "normal" }, it)
    ]
  }
  show heading.where(level: 1): it => heading-style(1, it)
  show heading.where(level: 2): it => heading-style(2, it)
  show heading.where(level: 3): it => heading-style(3, it)
  show raw: set text(font: tvs-style.code_font, size: tvs-style.code_pt * 1pt)
  show link: underline
  tvs-compose(body)
}
#let tvs-cover(meta) = {
  let profile = meta.at("profile", default: "base")
  set text(font: tvs-font(profile), fill: rgb(tvs-style.ink))
  set page(footer: none, header: if profile == "autoral" { tvs-head(meta, cover: true) } else { none })
  set par(justify: false, first-line-indent: 0pt)
  v(tvs-style.cover_before_pt * 1pt)
  tvs-cover-title(meta.title, meta.at("subtitle", default: ""), long: meta.at("long_title", default: false), integrated: meta.at("integrated", default: false))
  tvs-researchers(meta.at("people", default: ()), font: if profile == "autoral" { tvs-style.aux_font } else { tvs-style.base_font })
  set text(font: if profile == "autoral" { tvs-style.aux_font } else { tvs-style.base_font }, size: tvs-style.cover_description_pt * 1pt)
  set par(leading: (tvs-style.cover_aux_baseline_pt - tvs-style.cover_description_pt) * 1pt)
  for item in meta.at("details", default: ()) {
    [#text(weight: "bold", item.label) #item.value #linebreak()]
  }
  if meta.at("note", default: "") != "" {
    block(above: tvs-style.cover_note_before_pt * 1pt, meta.note)
  }
  if not meta.at("integrated", default: false) { pagebreak() }
}
