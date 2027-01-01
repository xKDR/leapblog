--[[
The Leap Journal: the article PDF, the part that has to read the article.

theme/pdf/preamble.tex says how a PDF looks. This filter does what a
stylesheet cannot, and never touches an article's words:

  first page   title, authors, date, "Cite as" (Chicago author-date, composed
               by the same citation engine and style as the web page)
  metadata     Title, Author, Subject, Keywords, the article's address
  web-only     raw HTML is turned into something paper can carry: the figure
               card keeps its title and notes, an HTML table becomes a table,
               a script or style block is dropped
  pictures     a GIF is replaced by the PNG still beside it (or its first
               frame); every picture is resampled for print into _cache/, so
               the PDF stays under 5 MB and the web images are not touched
  tables       each table gets the type size and column widths at which it
               fits the column
  small notes  a note the old posts set small is set in footnote size and
               kept with its table
  end matter   the author note is set in italics before the references; the
               reference list is set a size smaller, under "References"

It runs for the pdf format only (posts/_metadata.yml). PDF.md has the
plain-language account.
]]

local utils, path = pandoc.utils, pandoc.path
local stringify = utils.stringify

local SITE = "https://blog.theleapjournal.org"
local JOURNAL = "The Leap Journal"
local MONTHS = { "January", "February", "March", "April", "May", "June", "July",
  "August", "September", "October", "November", "December" }
-- the text block, in points and inches (theme/pdf/preamble.tex: textwidth=140mm)
local TEXT_PT = 140 / 25.4 * 72.27
local TEXT_IN = 140 / 25.4
local TEXT_HEIGHT_PT = (297 - 30 - 30) / 25.4 * 72.27

if not quarto.doc.is_format("pdf") then
  return {}
end

-- An article of three sections or more gets a table of contents: found when
-- the headings are read (headings(), near the end of this file).
local WANT_CONTENTS = false

local HERE = path.directory(quarto.utils.resolve_path("leap-pdf.lua"))
local INPUT = quarto.doc.input_file
local INPUT_DIR = path.directory(INPUT)
local ROOT = quarto.project.directory or path.normalize(path.join({ HERE, "..", ".." }))

local function warn(msg)
  io.stderr:write("leap-pdf: " .. msg .. "\n")
end

local function exists(p)
  local f = io.open(p, "rb")
  if f then f:close() return true end
  return false
end

local function latex(s) return pandoc.RawBlock("latex", s) end
local function ilatex(s) return pandoc.RawInline("latex", s) end

-- ---------------------------------------------------------------------------
-- The article's own front matter, read from the file: what Quarto has done to
-- the metadata by the time a filter runs differs from version to version.
-- ---------------------------------------------------------------------------
local function front_matter()
  local f = io.open(INPUT, "r")
  if not f then return {} end
  local text = f:read("a")
  f:close()
  local yaml = text:match("^%-%-%-\r?\n(.-)\r?\n%-%-%-")
  if not yaml then return {} end
  return pandoc.read("---\n" .. yaml .. "\n---\n", "markdown").meta
end

local function text_of(v)
  if v == nil then return nil end
  local s = stringify(v):gsub("%s+", " "):gsub("^%s+", ""):gsub("%s+$", "")
  if s == "" then return nil end
  return s
end

-- { {given=, family=} | {literal=} , ... } from `author:` in any of its forms
local function authors_of(fm)
  local out = {}
  local a = fm.author
  if a == nil then return out end
  if pandoc.utils.type(a) ~= "List" then a = { a } end
  for _, one in ipairs(a) do
    local n = one
    if pandoc.utils.type(one) == "table" and one.name ~= nil then n = one.name end
    if pandoc.utils.type(n) == "table" and (n.given or n.family or n.literal) then
      if n.literal then
        out[#out + 1] = { literal = text_of(n.literal) }
      else
        out[#out + 1] = { given = text_of(n.given) or "", family = text_of(n.family) or "" }
      end
    else
      -- a name written as one string: the last word is taken as the family
      -- name, as Quarto does. scripts/check-citations.py asks for the parts.
      local s = text_of(n) or ""
      local given, family = s:match("^(.*)%s+(%S+)$")
      if given then
        out[#out + 1] = { given = given, family = family }
      else
        out[#out + 1] = { literal = s }
      end
    end
  end
  return out
end

local function full_name(p)
  if p.literal then return p.literal end
  return (p.given .. " " .. p.family):gsub("^%s+", ""):gsub("%s+$", "")
end

-- the running head: (Singh, Suresh, and Thomas 2026), (Aggarwal et al. 2026)
local function running_authors(people)
  local n = {}
  for _, p in ipairs(people) do n[#n + 1] = p.literal or p.family end
  if #n == 0 then return "" end
  if #n == 1 then return n[1] end
  if #n == 2 then return n[1] .. " and " .. n[2] end
  if #n == 3 then return n[1] .. ", " .. n[2] .. ", and " .. n[3] end
  return n[1] .. " et al."
end

local function site_url()
  local f = io.open(path.join({ ROOT, "_quarto.yml" }), "r")
  if not f then return SITE end
  local text = f:read("a")
  f:close()
  local u = text:match("site%-url:%s*[\"']?([^\"'%s]+)")
  return (u or SITE):gsub("/+$", "")
end

local function article_url()
  local rel = path.make_relative(INPUT, ROOT):gsub("\\", "/")
  if rel:match("index%.qmd$") then
    rel = rel:gsub("index%.qmd$", "")
  else
    rel = rel:gsub("%.qmd$", ".html")
  end
  return site_url() .. "/" .. rel
end

-- The citation, composed by pandoc's citeproc with the journal's CSL file:
-- the engine and the style that write "Cite this article" on the web page,
-- so the two cannot disagree (CITATIONS.md gives the form).
local function cite_as(fm, people, iso, url)
  if #people == 0 or not iso or not fm.title then return nil end
  local csl_authors = {}
  for _, p in ipairs(people) do
    if p.literal then
      csl_authors[#csl_authors + 1] = { literal = p.literal }
    else
      csl_authors[#csl_authors + 1] = { family = p.family, given = p.given }
    end
  end
  local ref = {
    id = "leap-this-article",
    type = "article-magazine",
    title = fm.title,
    author = csl_authors,
    issued = iso,
    ["container-title"] = JOURNAL,
    URL = url,
  }
  local doc = pandoc.Pandoc({}, pandoc.Meta({
    references = { ref },
    nocite = pandoc.Inlines({ pandoc.Cite({ pandoc.Str("@leap-this-article") },
      { pandoc.Citation("leap-this-article", "AuthorInText") }) }),
    csl = path.join({ HERE, "chicago-author-date.csl" }),
    lang = "en-US",
  }))
  local ok, done = pcall(utils.citeproc, doc)
  if not ok then
    warn("could not compose the citation: " .. tostring(done))
    return nil
  end
  local found
  done:walk({
    Div = function(d)
      if not found and d.classes:includes("csl-entry") then
        found = utils.blocks_to_inlines(d.content)
      end
    end,
  })
  -- two authors, the first printed as written: no comma before "and"
  -- (scripts/label-articles.py does the same on the web page)
  if found and #people == 2 and people[1].literal then
    for i = 1, #found - 2 do
      if found[i].t == "Str" and found[i].text:match(",$") and found[i + 2].t == "Str" and found[i + 2].text == "and" then
        found[i] = pandoc.Str((found[i].text:gsub(",$", "")))
        break
      end
    end
  end
  return found
end

local function meta_values(meta)
  local fm = front_matter()
  local people = authors_of(fm)
  local names = {}
  for _, p in ipairs(people) do names[#names + 1] = full_name(p) end

  local iso = text_of(fm.date)
  local y, m, d
  if iso then y, m, d = iso:match("^(%d%d%d%d)%-(%d%d)%-(%d%d)") end
  local pretty
  if y then
    iso = y .. "-" .. m .. "-" .. d
    pretty = MONTHS[tonumber(m)] .. " " .. tonumber(d) .. ", " .. y
  else
    pretty, iso = iso, nil
  end

  local url = article_url()
  local keywords = {}
  local kw = fm.keywords or fm.categories
  if kw ~= nil then
    if pandoc.utils.type(kw) ~= "List" then kw = { kw } end
    for _, k in ipairs(kw) do
      local s = text_of(k)
      if s then keywords[#keywords + 1] = s end
    end
  end

  local function str(s) return pandoc.MetaInlines({ pandoc.Str(s) }) end
  -- for the PDF's own metadata: pandoc would write a quotation mark as ``
  local ESC = { ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}", ["%"] = "\\%", ["#"] = "\\#",
    ["&"] = "\\&", ["$"] = "\\$", ["_"] = "\\_", ["^"] = "\\textasciicircum{}", ["~"] = "\\textasciitilde{}" }
  local function raw(s)
    return pandoc.MetaInlines({ ilatex((s:gsub("[\\{}%%#&$_^~]", ESC))) })
  end
  local v = {}
  v.title = raw(text_of(fm.title) or "")
  if #names > 0 then
    v.authors = str(table.concat(names, ", "))
    -- on the first page: the names side by side, a wide space between, a
    -- line ending only between two names
    local line = pandoc.Inlines({})
    for i, name in ipairs(names) do
      line:insert(pandoc.Str((name:gsub(" ", "\u{A0}"))))
      if i < #names then line:insert(ilatex("\\hskip 2em plus 0.5em minus 0.5em ")) end
    end
    v["authors-line"] = pandoc.MetaInlines(line)
    -- hyperxmp reads a comma as the end of one author's name
    v["authors-meta"] = raw(table.concat(names, ", "))
    v.running = str(running_authors(people) .. (y and (" " .. y) or ""))
  end
  if pretty then
    v.date = str(pretty)
    v.dateline = str(pretty .. "  ·  " .. JOURNAL)
  else
    v.dateline = str(JOURNAL)
  end
  if iso then v["date-iso"] = str(iso) end
  v.url = raw(url)
  -- The address as the file's own description of itself carries it. An
  -- underscore written the LaTeX way (\_) is dropped there, so an address
  -- made only of plain characters is handed over letter for letter.
  if url:match("^[%w:/%._~%-]+$") then
    v["url-meta"] = pandoc.MetaInlines({ ilatex("\\detokenize{" .. url .. "}") })
  else
    v["url-meta"] = raw(url)
  end
  -- what the file says it is about: the abstract printed on its first page
  -- (the authors' own, else the journal's), else the one-line description
  local subject = text_of(fm.abstract) or text_of(fm["editors-abstract"]) or text_of(fm.description)
  if subject then v.subject = raw((subject:gsub("%s+", " "))) end
  if #keywords > 0 then v.keywords = raw(table.concat(keywords, ", ")) end
  -- the topics are not printed on the page: they are the file's Keywords
  if WANT_CONTENTS then v.toc = true end
  local c = cite_as(fm, people, iso, url)
  if c then v["cite-as"] = pandoc.MetaInlines(c) end
  meta["leap-pdf"] = v
  return meta, fm
end

-- ---------------------------------------------------------------------------
-- Raw HTML
-- ---------------------------------------------------------------------------
local function is_html(b)
  return b.t == "RawBlock" and b.format:match("^html") ~= nil
end

local function html_inlines(s)
  if not s or s:match("^%s*$") then return nil end
  local ok, doc = pcall(pandoc.read, s, "html")
  if not ok then return pandoc.Inlines({ pandoc.Str(s) }) end
  return utils.blocks_to_inlines(doc.blocks)
end

local function wrap_inline(cmd, inlines)
  local out = pandoc.Inlines({ ilatex("\\" .. cmd .. "{") })
  out:extend(inlines)
  out:insert(ilatex("}"))
  return pandoc.Plain(out)
end

-- The figure card of posts/_template.qmd: an opening raw block (title band),
-- the chart, a closing raw block (notes). Returns the blocks for the PDF.
local function figure_card(head, body, tail)
  local title = head:match('class="leap%-figure%-title"[^>]*>(.-)</span>')
    or head:match("<h4[^>]*>(.-)</h4>")
  local sub = head:match('class="leap%-figure%-head".-<p[^>]*>(.-)</p>')
  local notes = tail:match("<figcaption[^>]*>(.-)</figcaption>")
  local out = pandoc.Blocks({ latex("\\begin{leapcard}") })
  local t, s, n = html_inlines(title), html_inlines(sub), html_inlines(notes)
  if t then out:insert(wrap_inline("leapcardtitle", t)) end
  if s then out:insert(wrap_inline("leapcardsubtitle", s)) end
  out:insert(latex("\\nopagebreak\\vskip 6pt"))
  out:extend(body)
  out:insert(latex("\\nopagebreak"))
  if n then out:insert(wrap_inline("leapcardnotes", n)) end
  out:insert(latex("\\end{leapcard}"))
  return out
end

-- What stands in the PDF for something only a browser can show.
local function web_only_note(what)
  local url = article_url()
  return pandoc.Para({ ilatex("\\leapwebonly{"),
    pandoc.Str(what .. " It is on the web page: "),
    pandoc.Link({ pandoc.Str(url) }, url), pandoc.Str("."), ilatex("}") })
end

-- One raw HTML block that stands by itself.
local function html_block(text)
  local low = text:lower()
  local stripped = low:gsub("<!%-%-.-%-%->", ""):gsub("<script.-</script>", ""):gsub("<style.-</style>", "")
  if stripped:match("^%s*$") then return pandoc.Blocks({}) end
  if stripped:match("<iframe") or stripped:match("<video") or stripped:match("<audio")
    or stripped:match("<embed") or stripped:match("<object") or stripped:match("<canvas") then
    return pandoc.Blocks({ web_only_note("This part of the article is interactive.") })
  end
  local clean = text:gsub("<script.-</script>", ""):gsub("<style.-</style>", "")
  local ok, doc = pcall(pandoc.read, clean, "html")
  if not ok then return nil end
  return doc.blocks
end

local function html_in_blocks(blocks)
  local out, i, changed = pandoc.Blocks({}), 1, false
  while i <= #blocks do
    local b = blocks[i]
    if is_html(b) then
      changed = true
      local opens = b.text:match('<figure[^>]*class="[^"]*leap%-figure') and not b.text:match("</figure>")
      local j
      if opens then
        j = i + 1
        while j <= #blocks and not (is_html(blocks[j]) and blocks[j].text:match("</figure>")) do
          j = j + 1
        end
      end
      if opens and j <= #blocks then
        local body = pandoc.Blocks({})
        for k = i + 1, j - 1 do body:insert(blocks[k]) end
        out:extend(figure_card(b.text, body, blocks[j].text))
        i = j
      else
        local conv = html_block(b.text)
        if conv then out:extend(conv) else out:insert(b) end
      end
    else
      out:insert(b)
    end
    i = i + 1
  end
  if changed then return out end
  return nil
end

-- ---------------------------------------------------------------------------
-- Pictures
-- ---------------------------------------------------------------------------
local RASTER = { png = true, jpg = true, jpeg = true, gif = true, webp = true, tif = true, tiff = true, bmp = true }

local function ext_of(p)
  return (p:match("%.([%w]+)$") or ""):lower()
end

local function abs_path(src)
  if src:match("^%a[%w+.-]*://") or src:match("^data:") then return nil end
  local p = src:gsub("%%20", " ")
  if path.is_absolute(p) then return p end
  return path.normalize(path.join({ INPUT_DIR, p }))
end

local python_cmd
local function python()
  if python_cmd ~= nil then return python_cmd end
  python_cmd = false
  for _, c in ipairs({ os.getenv("QUARTO_PYTHON") or "", "python3", "python" }) do
    if c ~= "" then
      local ok = pcall(pandoc.pipe, c, { "-c", "import PIL" }, "")
      if ok then python_cmd = c break end
    end
  end
  if not python_cmd then
    warn("no Python with Pillow was found: pictures go into the PDF as they are (see PDF.md)")
  end
  return python_cmd
end

-- Resample every raster picture of the article for print, in one call.
-- Returns { [absolute source] = path to use }.
local function shrink(sources)
  local map = {}
  if #sources == 0 then return map end
  local py = python()
  if not py then return map end
  local req = { cache = path.join({ ROOT, "_cache", "pdf-images" }), width_in = TEXT_IN, images = sources }
  local ok, out = pcall(pandoc.pipe, py, { path.join({ HERE, "shrink-image.py" }) }, quarto.json.encode(req))
  if not ok then
    warn("pictures were not resampled: " .. tostring(out))
    return map
  end
  local decoded_ok, res = pcall(quarto.json.decode, out)
  if not decoded_ok or type(res) ~= "table" then
    warn("pictures were not resampled: the helper answered " .. tostring(out):sub(1, 200))
    return map
  end
  for src, r in pairs(res.images or {}) do
    -- Quarto reads a path that begins with "/" as one from the project's root
    local p = r.path
    if p ~= src and p:sub(1, #ROOT + 1) == ROOT .. "/" then p = p:sub(#ROOT + 1) end
    map[src] = p
  end
  for _, m in ipairs(res.messages or {}) do warn(m) end
  return map
end

local function pictures(doc)
  local sources, seen = {}, {}
  -- a GIF cannot go into a PDF: use the PNG still beside it when there is one
  doc = doc:walk({
    Image = function(img)
      local a = abs_path(img.src)
      if not a then return nil end
      if ext_of(a) == "gif" then
        local still = a:gsub("%.[gG][iI][fF]$", ".png")
        if exists(still) then
          img.src = img.src:gsub("%.[gG][iI][fF]$", ".png")
          a = still
        end
      end
      if RASTER[ext_of(a)] and exists(a) and not seen[a] then
        seen[a] = true
        sources[#sources + 1] = a
      end
      return img
    end,
  })
  local map = shrink(sources)
  return doc:walk({
    Image = function(img)
      local a = abs_path(img.src)
      if a and map[a] and map[a] ~= a then
        img.src = map[a]
        return img
      end
      if a and ext_of(a) == "gif" then
        -- no still, and the first frame could not be taken
        warn("a GIF has no PNG still beside it and could not be converted: " .. img.src)
        return pandoc.Emph({ pandoc.Str("[Animation: see the web page.]") })
      end
      return nil
    end,
  })
end

-- ---------------------------------------------------------------------------
-- Tables
-- ---------------------------------------------------------------------------
-- Type sizes to try, largest first: { size, leading } in points (\small,
-- \footnotesize, \scriptsize and one between, at 11 pt).
local SIZES = { { 10, 12 }, { 9, 11 }, { 8, 9.5 }, { 7.2, 8.6 } }
local COLSEP = 5

-- The width of a piece of text in ems. The figures are Latin Modern Roman's
-- own advance widths (Computer Modern), printable ASCII from the space on.
-- The cuts for small sizes run a little wider: WIDER allows for that.
local WIDER = 1.04
local ADVANCE = { 0.333, 0.278, 0.374, 0.833, 0.5, 0.833, 0.778, 0.278, 0.389, 0.389, 0.5, 0.778, 0.278,
  0.333, 0.278, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.278, 0.278, 0.778, 0.778, 0.778,
  0.472, 0.778, 0.75, 0.708, 0.722, 0.764, 0.681, 0.653, 0.785, 0.75, 0.361, 0.514, 0.778, 0.625, 0.917,
  0.75, 0.778, 0.681, 0.778, 0.736, 0.556, 0.722, 0.75, 0.75, 1.028, 0.75, 0.75, 0.611, 0.278, 0.5, 0.278,
  0.556, 0.75, 0.5, 0.5, 0.556, 0.444, 0.556, 0.444, 0.306, 0.5, 0.556, 0.278, 0.306, 0.528, 0.278, 0.833,
  0.556, 0.5, 0.556, 0.528, 0.392, 0.394, 0.389, 0.556, 0.528, 0.722, 0.528, 0.528, 0.444, 0.5, 0.278,
  0.5, 0.556 }
local OTHER = { [0xA0] = 0.333, [0x2013] = 0.5, [0x2014] = 1.0, [0x2018] = 0.278, [0x2019] = 0.278,
  [0x201C] = 0.472, [0x201D] = 0.472, [0x20B9] = 0.55, [0x20AC] = 0.627, [0xA3] = 0.75, [0xD7] = 0.778,
  [0x2026] = 0.67, [0x2022] = 0.5, [0xB7] = 0.278 }

local function em_width(s)
  local w = 0
  if not utf8.len(s) then return #s * 0.6 end
  for _, c in utf8.codes(s) do
    w = w + (ADVANCE[c - 31] or OTHER[c] or 0.62)
  end
  return w * WIDER
end

local function cell_lines(cell)
  -- the lines a cell would set if nothing wrapped, and whether it is simple
  local lines, simple = {}, true
  if #cell.contents > 1 then simple = false end
  for _, b in ipairs(cell.contents) do
    if b.t ~= "Plain" and b.t ~= "Para" then
      simple = false
      lines[#lines + 1] = stringify(b)
    else
      local cur = {}
      for _, il in ipairs(b.content) do
        if il.t == "LineBreak" then
          lines[#lines + 1] = stringify(pandoc.Inlines(cur))
          cur = {}
          simple = false
        else
          cur[#cur + 1] = il
        end
      end
      lines[#lines + 1] = stringify(pandoc.Inlines(cur))
    end
  end
  return lines, simple
end

local function table_rows(tbl)
  local rows = {}
  for _, r in ipairs(tbl.head.rows) do rows[#rows + 1] = { row = r, head = true } end
  for _, body in ipairs(tbl.bodies) do
    for _, r in ipairs(body.head) do rows[#rows + 1] = { row = r, head = true } end
    for _, r in ipairs(body.body) do rows[#rows + 1] = { row = r } end
  end
  for _, r in ipairs(tbl.foot.rows) do rows[#rows + 1] = { row = r } end
  return rows
end

-- Every row with each cell's own column. A cell that runs down several rows
-- (a row heading beside a two-line column heading) holds its column in the
-- rows under it, so the cells of those rows start one column further on.
local function placed_rows(tbl)
  local n, held, out = #tbl.colspecs, {}, {}
  for _, r in ipairs(table_rows(tbl)) do
    local cells, col = {}, 1
    for _, cell in ipairs(r.row.cells) do
      while col <= n and (held[col] or 0) > 0 do col = col + 1 end
      cells[#cells + 1] = { cell = cell, col = col }
      if cell.row_span > 1 then
        for c = col, math.min(n, col + cell.col_span - 1) do held[c] = cell.row_span end
      end
      col = col + cell.col_span
    end
    for c = 1, n do
      if (held[c] or 0) > 0 then held[c] = held[c] - 1 end
    end
    out[#out + 1] = { cells = cells, head = r.head }
  end
  return out
end

local function fit_table(tbl)
  local n = #tbl.colspecs
  if n == 0 then return nil end
  local nat, natb, min, simple = {}, {}, {}, true
  for i = 1, n do nat[i], natb[i], min[i] = 1, 1, 1 end
  local rows = placed_rows(tbl)
  for _, r in ipairs(rows) do
    for _, at in ipairs(r.cells) do
      local cell, col = at.cell, at.col
      local lines, s = cell_lines(cell)
      if not s then simple = false end
      if cell.col_span == 1 and col <= n then
        local bold = r.head and 1.15 or 1
        for _, line in ipairs(lines) do
          local w = em_width(line) * bold
          if w > nat[col] then nat[col] = w end
          if not r.head and w > natb[col] then natb[col] = w end
          -- (not %S: in some locales it takes the second byte of a
          -- no-break space for a space and cuts the character in two)
          for word in line:gmatch("[^ \t\r\n]+") do
            local ww = em_width(word) * bold
            -- a very long word can be hyphenated, a figure cannot; a word
            -- of ordinary length is given its room, or a narrow column
            -- fills with hyphens
            if #word >= 14 and word:match("^%a[%a%-]+%p?$") then ww = ww * 0.65 end
            if ww > min[col] then min[col] = ww end
          end
          -- A cell that runs down several rows (a row heading beside a
          -- two-line column heading) has those rows' height and no more:
          -- wrapped into more lines than that, it prints over the row below.
          if cell.row_span > 1 and w / cell.row_span * 1.2 > min[col] then
            min[col] = w / cell.row_span * 1.2
          end
        end
      end
    end
  end
  -- A cell across several columns (a heading over a group of columns): the
  -- columns under it must be, together, as wide as it is. Left out, a table
  -- with long group headings is taken for a narrow one and runs off the page.
  for _, r in ipairs(rows) do
    for _, at in ipairs(r.cells) do
      local cell, col = at.cell, at.col
      local last = col + cell.col_span - 1
      if cell.col_span > 1 and last <= n then
        local bold = r.head and 1.15 or 1
        local line_w, word_w = 0, 0
        for _, line in ipairs((cell_lines(cell))) do
          line_w = math.max(line_w, em_width(line) * bold)
          for word in line:gmatch("[^ \t\r\n]+") do
            word_w = math.max(word_w, em_width(word) * bold)
          end
        end
        local function widen(t, need)
          local have = 0
          for i = col, last do have = have + t[i] end
          if need > have then
            for i = col, last do t[i] = t[i] * need / have end
          end
        end
        widen(nat, line_w)
        widen(min, word_w)
      end
    end
  end
  -- A heading over several columns is centred over them, as on the web page
  -- (theme/leap.scss): every such cell of the header, and those of a row
  -- below it that has two or more.
  local function centre(list, every)
    for _, row in ipairs(list) do
      local spans = 0
      for _, cell in ipairs(row.cells) do
        if cell.col_span > 1 then spans = spans + 1 end
      end
      if every or spans > 1 then
        for _, cell in ipairs(row.cells) do
          if cell.col_span > 1 then cell.alignment = "AlignCenter" end
        end
      end
    end
  end
  centre(tbl.head.rows, true)
  for _, body in ipairs(tbl.bodies) do centre(body.head, true) centre(body.body) end
  -- A table that came from HTML carries its alignment on each cell
  -- (style="text-align: right"), and LaTeX wants it on the column: where the
  -- cells of a column agree, the column takes their alignment.
  local seen = {}
  for _, r in ipairs(rows) do
    for _, at in ipairs(r.cells) do
      local cell, col = at.cell, at.col
      if cell.col_span == 1 and col <= n and not r.head then
        local a = cell.alignment
        if seen[col] == nil then seen[col] = a elseif seen[col] ~= a then seen[col] = false end
      end
    end
  end
  local changed = false
  for i = 1, n do
    local a = tbl.colspecs[i][1]
    if seen[i] and seen[i] ~= "AlignDefault" and (a == "AlignDefault" or a == "AlignLeft") then
      tbl.colspecs[i][1] = seen[i]
      changed = true
    end
  end
  if changed then
    -- a cell across several columns (a panel's heading) with no alignment of
    -- its own starts at the left, as a browser sets it
    local function left(rows)
      for _, row in ipairs(rows) do
        for _, cell in ipairs(row.cells) do
          if cell.col_span > 1 and cell.alignment == "AlignDefault" then cell.alignment = "AlignLeft" end
        end
      end
    end
    left(tbl.head.rows)
    for _, body in ipairs(tbl.bodies) do left(body.head) left(body.body) end
    left(tbl.foot.rows)
  end

  -- pandoc's table: the columns share (linewidth - 2 tabcolsep (n - 1))
  local pad = 2 * COLSEP * (n - 1)
  local function sum(t, size)
    local s = 0
    for i = 1, n do s = s + t[i] * size end
    return s
  end

  -- In order of preference: as it stands, nothing wrapped, at one of the two
  -- larger sizes; wrapped into the column at the largest size at which no
  -- column is squeezed to its longest word; as it stands at a smaller size.
  -- Failing all that, the largest size at which every word still fits its
  -- column. A table too wide for the page even at the smallest size is tried
  -- again on a page turned sideways.
  local function choose(room)
    local function natural(k) return simple and sum(nat, SIZES[k][1]) <= room end
    local function wrapped(k) return sum(min, SIZES[k][1]) * 1.05 <= room * 0.9 end
    if natural(1) then return 1, false end
    if natural(2) then return 2, false end
    for k = 1, #SIZES do
      if k > 2 and natural(k) then return k, false end
      if wrapped(k) then return k, true end
    end
    for k = 1, #SIZES do
      if sum(min, SIZES[k][1]) * 1.05 <= room then return k, true end
    end
    return nil
  end
  local landscape = false
  local room = TEXT_PT - pad
  local chosen, wrap = choose(room)
  if not chosen then
    room = TEXT_HEIGHT_PT - pad
    chosen, wrap = choose(room)
    landscape = true
    if not chosen then
      chosen, wrap = #SIZES, true
      warn("a table of " .. n .. " columns is too wide for the page even turned sideways and at the "
        .. "smallest type: look at it in the PDF")
    end
  end
  local size = SIZES[chosen][1]

  -- Column widths come from what is in the columns. (Widths in the source
  -- are not used: in a pipe table they are only the number of dashes.)
  -- A table with a cell that runs down several rows is always given widths,
  -- even when nothing wraps: pandoc writes such a cell as
  -- \multirow{n}{=}, "as wide as the column", and a column left to find its
  -- own width has none, so LaTeX takes the whole line and pushes the columns
  -- after it off the page.
  local runs_down = false
  for _, r in ipairs(rows) do
    for _, at in ipairs(r.cells) do
      if at.cell.row_span > 1 then runs_down = true end
    end
  end
  if not wrap and not runs_down then
    for i = 1, n do tbl.colspecs[i][2] = nil end
  else
    local base, want, wanted, based = {}, {}, 0, 0
    for i = 1, n do
      base[i] = min[i] * size * 1.05
      want[i] = math.max(0, nat[i] * size - base[i])
      based = based + base[i]
      wanted = wanted + want[i]
    end
    -- The room left over is shared out in two rounds, each time to the
    -- columns that need least of it first. Round one brings every column
    -- up to the width of its entries (not its heading): a column of short
    -- entries ("12am - 6am") stays on one line, and a heading may wrap.
    -- Round two gives what is left towards the headings and the long cells.
    local spare = room - based
    local extra = {}
    for i = 1, n do extra[i] = 0 end
    local function share(wants)
      local order = {}
      for i = 1, n do order[i] = i end
      table.sort(order, function(a, b)
        if wants[a] ~= wants[b] then return wants[a] < wants[b] end
        return a < b
      end)
      for k, i in ipairs(order) do
        if spare > 0 and wants[i] > 0 then
          local give = math.min(wants[i], spare / (n - k + 1))
          extra[i] = extra[i] + give
          spare = spare - give
        end
      end
    end
    local first, rest = {}, {}
    for i = 1, n do
      first[i] = math.max(0, math.min(want[i], natb[i] * size - base[i]))
    end
    share(first)
    for i = 1, n do rest[i] = math.max(0, want[i] - extra[i]) end
    share(rest)
    local c, all = {}, 0
    for i = 1, n do
      c[i] = base[i] + extra[i]
      all = all + c[i]
    end
    local over = math.max(1, all / room)
    for i = 1, n do tbl.colspecs[i][2] = c[i] / over / room end
  end
  -- A short table stays on one page; a long one starts with room for its
  -- header and a few rows.
  local lines = 3
  if #tbl.caption.long > 0 then lines = lines + 2 end
  for _, r in ipairs(rows) do
    local most = 1
    for _, at in ipairs(r.cells) do
      local cell, col = at.cell, at.col
      if cell.col_span == 1 and col <= n and tbl.colspecs[col][2] then
        local w = 0
        for _, line in ipairs((cell_lines(cell))) do w = w + em_width(line) * size end
        most = math.max(most, math.ceil(w / math.max(1, tbl.colspecs[col][2] * room)))
      end
    end
    lines = lines + most
  end
  local height = lines * SIZES[chosen][2] * 1.12
  local need = height <= 0.40 * TEXT_HEIGHT_PT and height or 8 * SIZES[chosen][2]
  local before = string.format("\\leapnexttable{\\fontsize{%.1fpt}{%.1fpt}\\selectfont}", size, SIZES[chosen][2])
  tbl.classes:insert("leap-fitted")
  if landscape then
    return { latex("\\begin{landscape}" .. before) }, { latex("\\end{landscape}") }
  end
  return { latex(string.format("\\leapneed{%.0fpt}", need + 12) .. before) }, {}
end

-- A table in a float (`: Caption {#tbl-1}`): the float must keep the table as
-- its only content, or Quarto writes the caption into every page's header
-- row. So the size is said just before the float, not inside it.
local function fit_float(float, node)
  local before, after
  local function fit(tbl)
    if tbl.classes:includes("leap-fitted") then return nil end
    local b, a = fit_table(tbl)
    if b and not before then before, after = b, a end
    return tbl
  end
  local content = float.content
  if pandoc.utils.type(content) == "Block" then
    if content.t == "Table" then
      content = fit(content) or content
    else
      content = content:walk({ Table = fit })
    end
  else
    content = pandoc.Blocks(content):walk({ Table = fit })
  end
  if not before then return nil end
  float.content = content
  local out = pandoc.Blocks(before)
  out:insert(node)
  out:extend(after)
  return out
end

-- The PDF numbers the tables the web page numbers, and no others. A table
-- with a caption but no {#tbl-} label has no number on the web page: its
-- caption is set above it as it was written, in the caption's type, and the
-- table is not counted. Numbering it would print "Table 4: Table 3a: ..." and
-- put every later table one out. A label the author typed by hand ("Table 1:",
-- "Table 3a:", "Table.1:") is set in the weight of a label.
local function typed_caption(tbl)
  local long = tbl.caption.long
  if #long == 0 or tbl.identifier:match("^tbl%-") then return nil end
  local il = pandoc.utils.blocks_to_inlines(long)
  if #il == 0 then return nil end
  local label = 0       -- how many of the first pieces are the typed label
  if il[1].t == "Str" and il[1].text:match("^Table%.%d+%a?[:.]$") then
    label = 1
  elseif #il >= 3 and il[1].t == "Str" and il[1].text == "Table" and il[2].t == "Space"
    and il[3].t == "Str" and il[3].text:match("^%d+%a?[:.]$") then
    label = 3
  end
  local out = pandoc.Inlines({ ilatex("\\leaptypedcaption{") })
  if label > 0 then
    local bold = pandoc.Inlines({})
    for i = 1, label do bold:insert(il[i]) end
    out:insert(pandoc.Strong(bold))
  end
  for i = label + 1, #il do out:insert(il[i]) end
  out:insert(ilatex("}"))
  tbl.caption = pandoc.Caption()
  return pandoc.Plain(out)
end

local function fit_plain(tbl)
  if tbl.classes:includes("leap-fitted") then return nil end
  local before, after = fit_table(tbl)      -- first: it keeps room for the caption
  if not before then return nil end
  local caption = typed_caption(tbl)
  local out = pandoc.Blocks(before)
  if not tbl.identifier:match("^tbl%-") then
    out[#out] = latex(out[#out].text .. "\\leapplaintable")      -- takes no number
  end
  if caption then out:insert(caption) end
  out:insert(tbl)
  out:extend(after)
  return out
end

-- ---------------------------------------------------------------------------
-- Small notes
-- ---------------------------------------------------------------------------
-- A note the old posts set in small type, under a table
-- (`::: {.leap-small-note}`): set in footnote size. Where a table is just
-- above it, the table is told before it starts, so that room is found for the
-- two together and no page ends between them.
local function is_table(b)
  return b ~= nil and (b.t == "Table"
    or (b.t == "Div" and b.attributes["__quarto_custom_type"] == "FloatRefTarget"))
end

-- A table or a figure card asks for its room after the heading above it, and
-- would then start a new page alone, leaving the heading at the foot of the
-- page before. So the room is asked for before the heading as well.
local function said(b)
  -- LaTeX said for the table that follows, or its hand-numbered caption
  return b.t == "RawBlock" or (b.t == "Plain" and b.content[1] ~= nil and b.content[1].t == "RawInline"
    and b.content[1].text == "\\leaptypedcaption{")
end

local function keep_headings(blocks)
  local out, changed = pandoc.Blocks({}), false
  for i, b in ipairs(blocks) do
    out:insert(b)
    local need
    if b.t == "RawBlock" and b.format == "latex" then
      local pt = b.text:match("^\\leapneed{(%d+)pt}")
      if pt then need = pt .. "pt" end
      if b.text == "\\begin{leapcard}" then need = "0.3\\textheight" end
    end
    if need then
      -- back over what was said for this table, to the headings above it
      local j = #out - 1
      while j > 0 and said(out[j]) do j = j - 1 end
      if j > 0 and out[j].t == "Header" then
        while j > 1 and out[j - 1].t == "Header" do j = j - 1 end
        out:insert(j, latex("\\leapneed{\\dimexpr " .. need .. "+60pt\\relax}"))
        changed = true
      end
    end
  end
  if changed then return out end
  return nil
end

local function small_notes(blocks)
  local out, changed = pandoc.Blocks({}), false
  for _, b in ipairs(blocks) do
    if b.t == "Div" and b.classes:includes("leap-small-note") then
      changed = true
      -- the table above, past the LaTeX said just before it and after it
      local j = #out
      while j > 0 and out[j].t == "RawBlock" do j = j - 1 end
      if is_table(out[j]) then
        while j > 1 and said(out[j - 1]) do j = j - 1 end
        local lines = math.max(1, math.ceil(em_width(stringify(b)) * 9 / TEXT_PT))
        out:insert(j, latex(string.format("\\leapholdnote{%dpt}", lines * 11 + 12)))
      end
      out:insert(latex("\\begin{leapnote}"))
      out:extend(b.content)
      out:insert(latex("\\end{leapnote}"))
    else
      out:insert(b)
    end
  end
  if changed then return out end
  return nil
end

-- ---------------------------------------------------------------------------
-- Long terms in a definition list
-- ---------------------------------------------------------------------------
-- LaTeX sets the term of a definition list in a box, which cannot be broken:
-- a term longer than the line (a whole question, say) runs off the page. Such
-- a term is set as the first words of its definition instead, in the same
-- type and place, and wraps. Terms that fit are left alone.
local function long_terms(list)
  local changed = false
  for _, item in ipairs(list.content) do
    local term, first = item[1], item[2][1] and item[2][1][1]
    if em_width(stringify(term)) * 11 * 1.15 > 0.95 * TEXT_PT then      -- bold 11 pt
      local inlines = pandoc.Inlines({ ilatex("\\leaplongterm{") })
      inlines:extend(term)
      inlines:insert(ilatex("}"))
      if first and (first.t == "Plain" or first.t == "Para") then
        inlines:extend(first.content)
        first.content = inlines
      elseif item[2][1] then
        item[2][1]:insert(1, pandoc.Plain(inlines))
      end
      item[1] = pandoc.Inlines({})
      changed = true
    end
  end
  if changed then return list end
  return nil
end

-- ---------------------------------------------------------------------------
-- Captions and long addresses
-- ---------------------------------------------------------------------------
-- The PDF numbers the figures the web page numbers, and no others. A picture
-- with a caption but no {#fig-} label has no number on the web page: its
-- caption is printed as it was written. If the author numbered it by hand
-- ("Figure 1: ..."), numbering it again would print "Figure 1: Figure 1: ...";
-- the typed label is set in the weight of a label instead.
local function unnumbered_figure(fig)
  if fig.identifier:match("^fig%-") then return nil end
  local long = fig.caption.long
  if #long == 0 then return nil end
  local first = long[1]
  if first.t == "Plain" or first.t == "Para" then
    local il = first.content
    if #il >= 3 and il[1].t == "Str" and (il[1].text == "Figure" or il[1].text == "Fig.")
      and il[2].t == "Space" and il[3].t == "Str" and il[3].text:match("^%d+%a?[:.]$") then
      local out = pandoc.Inlines({ pandoc.Strong({ il[1], il[2], il[3] }) })
      for i = 4, #il do out:insert(il[i]) end
      first.content = out
    end
  end
  -- Said just before the figure and carried out as it opens, so it holds for
  -- this figure alone (Quarto writes the figure itself and keeps nothing put
  -- inside it). The counter is put back, so the numbered figures count as
  -- they do on the web page.
  return { latex("\\leapplainfigure"), fig }
end

-- A web address typed as plain words (in a reference list, say) is one long
-- word to LaTeX, which cannot break it and lets it run into the margin. It
-- may break after a slash, a dot, a hyphen, an underscore and the like. An
-- address that is a link is left to LaTeX, which breaks those itself.
local function breakable(str)
  local t = str.text
  if #t < 30 or not (t:match("://") or t:match("^www%.") or #t >= 45) then return nil end
  local out, last = pandoc.Inlines({}), 1
  for stop in t:gmatch("[^/_%.%-?&=+#~%%]*[/_%.%-?&=+#~%%]+()") do
    if stop <= #t then
      out:insert(pandoc.Str(t:sub(last, stop - 1)))
      out:insert(ilatex("\\allowbreak{}"))
      last = stop
    end
  end
  if last == 1 then return nil end
  out:insert(pandoc.Str(t:sub(last)))
  return out
end

-- ---------------------------------------------------------------------------
-- The end of an article
-- ---------------------------------------------------------------------------
local function is_references(b)
  if b.t ~= "Header" then return false end
  -- ("References:" too: a colon or full stop after the word is not part of it)
  local t = stringify(b.content):lower():gsub("^%s+", ""):gsub("[%s:%.]+$", "")
  return t == "references" or t == "bibliography" or t == "selected references"
    or t == "selected bibliography"
end

local function is_author_note(b)
  return b.t == "Div" and b.classes:includes("leap-author-note")
end

local function end_matter(blocks, meta)
  -- the last "References" heading at the top level
  local r
  for i, b in ipairs(blocks) do
    if is_references(b) then r = i end
  end
  local has_bib = meta.bibliography ~= nil or meta.references ~= nil
  local has_refs_div = false
  pandoc.Pandoc(blocks):walk({ Div = function(d) if d.identifier == "refs" then has_refs_div = true end end })

  local before, section, after, notes = pandoc.Blocks({}), pandoc.Blocks({}), pandoc.Blocks({}), pandoc.Blocks({})
  local heading
  if r then
    heading = blocks[r]
    heading.content = pandoc.Inlines({ pandoc.Str("References") })
    local level = heading.level
    local closed = false
    for i, b in ipairs(blocks) do
      if i < r then
        before:insert(b)
      elseif i > r then
        if closed then
          after:insert(b)
        elseif b.t == "Header" and b.level <= level then
          closed = true
          after:insert(b)
        elseif is_author_note(b) then
          notes:insert(b)          -- written after the references: it goes above them
        else
          section:insert(b)
        end
      end
    end
  else
    before = blocks
  end

  if has_bib and not has_refs_div then
    -- formatted references (refs.bib): under "References", after anything typed
    if not heading then
      heading = pandoc.Header(1, { pandoc.Str("References") }, pandoc.Attr("references", { "unnumbered" }))
    end
    section:insert(pandoc.Div({}, pandoc.Attr("refs")))
  end

  local function note(b)
    local out = pandoc.Blocks({ latex("\\begin{leapauthornote}") })
    out:extend(b.content)
    out:insert(latex("\\end{leapauthornote}"))
    return out
  end

  local out = pandoc.Blocks({})
  for _, b in ipairs(before) do
    if is_author_note(b) then out:extend(note(b)) else out:insert(b) end
  end
  for _, b in ipairs(notes) do out:extend(note(b)) end
  if heading then
    out:insert(heading)
    out:insert(latex("\\begin{leaprefs}"))
    out:extend(section)
    out:insert(latex("\\end{leaprefs}"))
  end
  for _, b in ipairs(after) do
    if is_author_note(b) then out:extend(note(b)) else out:insert(b) end
  end
  return out
end

-- ---------------------------------------------------------------------------
-- Headings
-- ---------------------------------------------------------------------------
-- A paper's sections are numbered: 1, 1.1, 1.1.1. An article on the web
-- starts its headings at any level and may skip one (a third-level heading
-- with no second above it), so first each heading is given the level its
-- place in the article implies: one below the nearest heading above it that
-- is of a higher rank. Then the numbers are left to LaTeX, except:
--   * where the author numbered the headings by hand ("1. ...", "II. ..."),
--     no heading is numbered, or they would be numbered twice (two headings
--     so numbered are the sign: one alone may be a name, "L. G. Balakrishnan");
--   * where fewer than two headings would take a number, none does;
--   * the headings of the end matter (References, Acknowledgements, an
--     appendix, anything after the reference list) take none, as in any paper.
local PLAIN_HEADINGS = { ["references"] = true, ["bibliography"] = true, ["selected references"] = true,
  ["selected bibliography"] = true, ["acknowledgements"] = true, ["acknowledgments"] = true,
  ["acknowledgement"] = true, ["acknowledgment"] = true, ["notes"] = true, ["endnotes"] = true,
  ["sources"] = true, ["further reading"] = true }

local function heading_text(h)
  return (stringify(h.content):gsub("^%s+", ""):gsub("%s+$", ""))
end

local function plain_heading(h)
  local t = heading_text(h):lower():gsub("[%s:%.]+$", "")
  return PLAIN_HEADINGS[t] or t:match("appendix") ~= nil or t:match("^annex") ~= nil
end

local function headings(doc)
  local typed, stack, top = 0, {}, 0
  doc = doc:walk({
    Header = function(h)
      while #stack > 0 and stack[#stack] >= h.level do table.remove(stack) end
      stack[#stack + 1] = h.level
      h.level = #stack
      local t = heading_text(h)
      if t:match("^%(?%d+[%.%):]%s") or t:match("^%d+%.%d") or t:match("^%(?[IVX]+[%.%):]%s")
        or t:match("^Section%s+%d") or t:match("^Part%s+[%dIVX]") then
        typed = typed + 1
      end
      if h.level == 1 and not plain_heading(h) then top = top + 1 end
      return h
    end,
  })
  local number = typed < 2 and top >= 2
  WANT_CONTENTS = top >= 3
  local ended = false      -- past the reference list: what follows is end matter
  return doc:walk({
    Header = function(h)
      if not number or ended or plain_heading(h) then
        if h.level == 1 and is_references(h) then ended = true end
        if not h.classes:includes("unnumbered") then h.classes:insert("unnumbered") end
        return h
      end
      return nil
    end,
  })
end

-- ---------------------------------------------------------------------------
return {
  {
    Blocks = html_in_blocks,
    -- inline HTML that has a plain equivalent: <br>, <sub>, <sup>, <em>, ...
    Inlines = function(inlines)
      local WRAP = { sub = pandoc.Subscript, sup = pandoc.Superscript, em = pandoc.Emph, i = pandoc.Emph,
        strong = pandoc.Strong, b = pandoc.Strong, u = pandoc.Underline, s = pandoc.Strikeout }
      local function tag(il)
        if il.t == "RawInline" and il.format:match("^html") then
          local close, name = il.text:match("^<(/?)(%a+)[^>]*>$")
          if name then return name:lower(), close == "/" end
        end
      end
      local function convert(list, from, stop)
        -- inlines from `from` up to the closing tag `stop`; returns them and the next index
        local out, i = pandoc.Inlines({}), from
        while i <= #list do
          local name, closing = tag(list[i])
          if name == "br" then
            out:insert(pandoc.LineBreak())
          elseif name and closing and name == stop then
            return out, i + 1, true
          elseif name and not closing and WRAP[name] then
            local inner, nxt, closed = convert(list, i + 1, name)
            if closed then
              out:insert(WRAP[name](inner))
              i = nxt - 1
            else
              out:insert(list[i])
            end
          else
            out:insert(list[i])
          end
          i = i + 1
        end
        return out, i, false
      end
      local found = false
      for _, il in ipairs(inlines) do
        if tag(il) then found = true break end
      end
      if not found then return nil end
      return (convert(inlines, 1, nil))
    end,
  },
  {
    -- An executed chunk whose result exists only as HTML (an interactive
    -- Plotly chart): Quarto prints this sentence in its place.
    CodeBlock = function(cb)
      if cb.text:match("^Unable to display output for mime type") then
        return web_only_note("This chart is interactive.")
      end
      return nil
    end,
  },
  { FloatRefTarget = fit_float },
  {
    -- A figure of several pictures (panels one above the other, or in a
    -- grid): together they must fit on one page with their titles and the
    -- caption, so each row of panels may take its share of 70% of the
    -- page's height. Said just before the figure and carried out as it
    -- opens: a block put inside the figure would be taken for a panel.
    FloatRefTarget = function(float, node)
      local content = float.content
      if pandoc.utils.type(content) == "Block" then content = pandoc.Blocks({ content }) end
      local n = 0
      pandoc.Blocks(content):walk({ Image = function() n = n + 1 end })
      if n < 2 then return nil end
      local cols = 1
      local attr = float.attributes or {}
      if attr["layout-ncol"] then
        cols = tonumber(attr["layout-ncol"]) or 1
      elseif attr["layout-nrow"] then
        cols = math.ceil(n / (tonumber(attr["layout-nrow"]) or n))
      end
      local rows = math.ceil(n / math.max(1, cols))
      if rows < 2 then return nil end
      return { latex(string.format("\\leappanels{%.3f}", 0.70 / rows)), node }
    end,
  },
  { Table = fit_plain },
  { Blocks = small_notes },
  { Blocks = keep_headings },
  { Figure = unnumbered_figure },
  { DefinitionList = long_terms },
  {
    -- A paragraph that is nothing but a line break (a spacer carried over
    -- from the old blog) has no words: on paper it would only open a gap,
    -- and at the top of a page an odd one.
    Para = function(p)
      local pictures, other = 0, false
      for _, il in ipairs(p.content) do
        if il.t == "Image" then
          pictures = pictures + 1
        elseif il.t ~= "LineBreak" and il.t ~= "Space" and il.t ~= "SoftBreak" then
          other = true
        end
      end
      if other then return nil end
      if pictures == 0 then return {} end
      -- A paragraph that is only a picture (one with no caption): centred,
      -- and not indented as a paragraph of words is, or a picture as wide
      -- as the text would stand that much into the margin.
      return { latex("\\begin{center}"), pandoc.Plain(p.content), latex("\\end{center}") }
    end,
  },
  {
    traverse = "topdown",
    Link = function(l) return l, false end,       -- not inside a link
    Code = function(c) return c, false end,
    Str = breakable,
  },
  {
    Pandoc = function(doc)
      doc = pictures(doc)
      doc = headings(doc)
      doc.meta = meta_values(doc.meta)
      doc.blocks = end_matter(doc.blocks, doc.meta)
      return doc
    end,
  },
}
