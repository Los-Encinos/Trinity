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
  local fn
  if d.classes:includes("tvs-formal") then fn = "tvs-formal"
  elseif d.classes:includes("tvs-preliminary") then fn = "tvs-preliminary"
  elseif d.classes:includes("tvs-references") then fn = "tvs-bibliography"
  elseif d.classes:includes("tvs-continued") then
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
return {{Para = formal, Table = align_table}, {Div = component}}
