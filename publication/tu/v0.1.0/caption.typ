// Edition-level completion of the TVS label rule; shared metrics stay canonical.
#show figure.caption: it => context {
  set text(size: tvs-style.caption_pt * 1pt)
  set par(leading: (tvs-style.caption_baseline_pt - tvs-style.caption_pt) * 1pt,
    first-line-indent: 0pt, spacing: 0pt)
  if it.numbering != none {
    [#strong[#it.supplement #it.counter.display(it.numbering):] #it.body]
  } else { it.body }
}
