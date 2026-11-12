// Authorial composition, using original installed font weights.
#import "templates/composition.typ": *
#set text(fill: rgb("#050505"), size: 11pt)
#set page(margin: (top: 3.1cm, bottom: 2.4cm, left: 2.6cm, right: 2.6cm),
  header: [#align(right)[#image("assets/logo.png", width: 2.8cm)]#line(length: 100%, stroke: 0.35pt)],
  footer: align(right, counter(page).display()))
#show heading.where(level: 1): set text(size: 17pt, weight: "bold")
#show heading.where(level: 2): set text(size: 13pt, weight: "bold")
#show heading.where(level: 3): set text(size: 11pt, weight: "bold", style: "italic")
