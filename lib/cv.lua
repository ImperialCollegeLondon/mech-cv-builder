-- Pandoc filter used for both the PDF (Typst) and the website (HTML).
-- 1. "### Title" followed by a line of *dates* becomes one entry, with the dates on the right.
-- 2. Links to other .md pages point to the .html pages instead.
-- 3. PDF only: images that are missing or can't be shown are replaced by a short note,
--    so one bad image doesn't break the whole PDF.

local is_typst = FORMAT:match("typst") ~= nil
local pdf_types = { png = true, jpg = true, jpeg = true, gif = true, svg = true, webp = true }

local function is_date_para(b)
  return b and b.t == "Para" and #b.content == 1 and b.content[1].t == "Emph"
end

local function typst_inline(inlines)
  local s = pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), "typst")
  return (s:gsub("%s+$", ""))
end

function Blocks(blocks)
  local out = pandoc.List()
  local i = 1
  while i <= #blocks do
    local b = blocks[i]
    if b.t == "Header" and b.level == 3 and is_date_para(blocks[i + 1]) then
      local date = blocks[i + 1].content[1].content
      if is_typst then
        out:insert(pandoc.RawBlock("typst",
          "#entry[" .. typst_inline(b.content) .. "][" .. typst_inline(date) .. "]"))
      else
        out:insert(pandoc.Div({ b, pandoc.Para({ pandoc.Span(date, { class = "date" }) }) },
          { class = "entry-head" }))
      end
      i = i + 2
    else
      out:insert(b)
      i = i + 1
    end
  end
  return out
end

function Link(l)
  if not l.target:match("^%a[%w+.-]*:") and not l.target:match("^#") then
    -- Links to the student's own pages only work on the website, so the PDF keeps just the text.
    if is_typst then return l.content end
    l.target = (l.target:gsub("%.md$", ".html"):gsub("%.md#", ".html#"))
  end
  return l
end

function Image(img)
  if not is_typst then return nil end
  local src = img.src:gsub("%%20", " ")
  local why
  if src:match("^%a+:") then
    why = "web image, not shown in PDF"
  else
    local ext = (src:match("%.(%w+)$") or ""):lower()
    local f = io.open(src, "rb")
    if not f then
      why = "image not found: " .. src
    else
      f:close()
      if not pdf_types[ext] then why = "can't show ." .. ext .. " images, use JPG or PNG" end
    end
  end
  if why then
    return pandoc.Emph({ pandoc.Str("[" .. why .. "]") })
  end
  img.src = src
  return img
end
