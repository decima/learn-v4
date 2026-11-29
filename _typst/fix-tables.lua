-- Lua filter for Typst output:
-- 1. Clears rigid percentage column widths on Markdown tables so Typst computes
--    clean, non-overlapping column widths automatically.
-- 2. Cleans meaningless auto-generated image captions like "img.png".

function Table(tbl)
  if FORMAT:match("typst") then
    for i, colspec in ipairs(tbl.colspecs) do
      -- Reset explicit width to nil so Typst auto-sizes columns cleanly
      tbl.colspecs[i] = { colspec[1], nil }
    end
    return tbl
  end
end

function Image(img)
  if FORMAT:match("typst") then
    local caption = pandoc.utils.stringify(img.caption)
    if caption:match("^img%.%w+$") or caption:match("^image%d*%.%w+$") then
      img.caption = {}
    end
    return img
  end
end
