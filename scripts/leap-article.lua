-- What an article's web page needs worked out from its text, when it is built
-- (registered in posts/_metadata.yml; the PDF is left alone).
--
--   1. How long it takes to read, at 230 words a minute, without the
--      references or the code: "5 min read" in the title block, and the
--      progress box and reading bar count down from it.
--   2. Code written as plain blocks is folded, like the code Quarto runs
--      (`code-fold`), so that every block starts closed.

local A_MINUTE = 230

local function is_references(header)
  local t = pandoc.utils.stringify(header):lower():gsub("%s*:?%s*$", ""):gsub("^selected ", "")
  return t == "references" or t == "reference" or t == "bibliography" or t == "sources" or t == "source"
end

local function words(blocks)
  local nothing = function() return {} end
  local text = pandoc.Blocks(blocks):walk({
    CodeBlock = nothing, RawBlock = nothing, RawInline = nothing, Note = nothing,
    Div = function(d)                     -- what a chunk of code printed is not prose
      if d.classes:includes("cell-output") or d.identifier == "refs" then return {} end
    end,
  })
  local n = 0
  pandoc.Blocks(text):walk({ Str = function(s)
    if s.text:find("[%w\128-\255]") then n = n + 1 end
  end })
  return n
end

local function reading_time(doc)
  local prose, skip = {}, nil
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and skip and block.level <= skip then skip = nil end
    if block.t == "Header" and is_references(block) then skip = block.level end
    if not skip then table.insert(prose, block) end
  end
  return math.max(1, math.floor(words(prose) / A_MINUTE + 0.5))
end

-- the same box Quarto puts round a folded chunk
local function folded(code)
  return pandoc.Blocks({
    pandoc.RawBlock("html", '<details class="code-fold"><summary>Show the code</summary>'),
    code,
    pandoc.RawBlock("html", "</details>"),
  })
end

function Pandoc(doc)
  if not quarto.doc.is_format("html") then return nil end
  doc.meta["read-minutes"] = pandoc.MetaString(tostring(reading_time(doc)))
  doc.blocks = doc.blocks:walk({
    traverse = "topdown",
    -- Quarto's own chunks are folded by `code-fold`, and their printed output
    -- is not code: neither is touched
    Div = function(d)
      if d.classes:includes("cell") then return d, false end
    end,
    CodeBlock = function(c)
      if c.classes:includes("cell-code") then return nil end
      return folded(c), false
    end,
  })
  return doc
end
