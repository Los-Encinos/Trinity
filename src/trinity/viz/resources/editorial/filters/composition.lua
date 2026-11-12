-- Semantic blocks shared by TVS publications. Scientific text is not rewritten.
local function formal(p)
  if p.content[1] and p.content[1].t == "Strong" then
    local label = pandoc.utils.stringify(p.content[1])
    for _, category in ipairs({"Definición", "Proposición", "Demostración", "Principio", "Resultado", "Observación", "Nota"}) do
      if label:match("^" .. category .. "[%s%.]") then
        return pandoc.Div({p}, pandoc.Attr("", {"tvs-formal"}))
      end
    end
  end
end
local function component(d)
  if not FORMAT:match("typst") then return d end
  -- Preserve the bibliography anchor until citeproc has populated it.
  if d.identifier == "refs" then return d end
  local fn
  if d.classes:includes("tvs-formal") then fn = "tvs-formal"
  elseif d.classes:includes("tvs-preliminary") then fn = "tvs-preliminary"
  elseif d.classes:includes("tvs-references") then fn = "tvs-bibliography"
  elseif d.classes:includes("tvs-continued") then
    if not d.attributes.reference or not d.attributes.reference:match("^tbl%-%w[%w%-_]*$") then
      error("tvs-continued requires reference=tbl-ID")
    end
    if d.attributes.keep and d.attributes.keep ~= "true" and d.attributes.keep ~= "false" then
      error("tvs-continued keep must be true or false")
    end
    local keep = d.attributes.keep == "true" and ", keep: true" or ""
    fn = "tvs-continued(<" .. d.attributes.reference .. ">" .. keep .. ")"
  end
  if fn then
    local result = pandoc.Blocks({pandoc.RawBlock("typst", "#" .. fn .. "[")})
    result:extend(d.content)
    result:insert(pandoc.RawBlock("typst", "]"))
    return result
  end
end
local function align_table(t)
  for _, spec in ipairs(t.colspecs) do
    if spec[1] == "AlignDefault" then spec[1] = "AlignLeft" end
  end
  return t
end
local function escape(s)
  return (s or ""):gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;")
end
local function publication(doc)
  local file = io.open("publication.json", "r")
  if not file then return doc end
  local meta = pandoc.json.decode(file:read("*a"))
  file:close()
  doc.meta.title = pandoc.MetaString("")
  doc.meta.pagetitle = pandoc.MetaString(meta.title)
  doc.meta["number-sections"] = pandoc.MetaBool(meta.number_sections == true)
  if FORMAT:match("html") then
    doc.meta.toc = pandoc.MetaBool(meta.toc ~= false)
    doc.meta["include-in-header"] = doc.meta["include-in-header"] or pandoc.MetaList({})
    local classes = "cover tvs-" .. (meta.profile or "base")
    if meta.long_title then classes = classes .. " tvs-long-title" end
    if meta.integrated then classes = classes .. " tvs-integrated" end
    local html = '<header class="' .. classes .. '"><div class="tvs-cover-head"><div><p class="classification">'
      .. escape(meta.classification) .. '</p><p class="description">' .. escape(meta.description)
      .. '</p></div><img src="assets/logo.png" alt="Trinity" class="logo"></div>'
      .. '<div class="tvs-title-group"><h1>' .. escape(meta.title) .. '</h1><p class="subtitle">'
      .. escape(meta.subtitle) .. '</p></div>'
    if meta.people and #meta.people > 0 then
      html = html .. '<section class="tvs-researchers" aria-label="Investigadores y contribuciones"><p>Investigadores y contribuciones</p>'
      for _, person in ipairs(meta.people) do
        html = html .. '<div class="tvs-person"><strong>' .. escape(person.name) .. '</strong><br>' .. escape(person.contribution) .. '</div>'
      end
      html = html .. '</section>'
    end
    html = html .. '<div class="tvs-details">'
    for _, item in ipairs(meta.details or {}) do
      html = html .. '<p><strong>' .. escape(item.label) .. '</strong> ' .. escape(item.value) .. '</p>'
    end
    html = html .. '</div><p class="tvs-cover-note">' .. escape(meta.note) .. '</p></header>'
    doc.blocks:insert(1, pandoc.RawBlock("html", html))
  elseif FORMAT:match("typst") then
    doc.blocks:insert(1, pandoc.RawBlock("typst", '#tvs-cover(json("publication.json"))'))
  end
  return doc
end
return {{Para = formal, Table = align_table}, {Div = component}, {Pandoc = publication}}
