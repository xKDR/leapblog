--[[ The credit for an article's thumbnail, when the thumbnail starts from
someone else's picture (a satellite view, a map, an old chart).

The article's header carries it on one line:

    thumbnail-credit: "Contains modified Copernicus Sentinel data 2026."

This filter prints it as a small line at the very end of the article's web
page, so it is there even with scripts off. js/article-cite.js then moves it
to sit under the citation box, above the references. An article with no such
line is left exactly as it was. Web pages only: the PDF does not show the
thumbnail. Which pictures may be used, and what each asks for, is in
prompts/thumbnails/README.md. ]]

function Pandoc(doc)
  local credit = doc.meta["thumbnail-credit"]
  if not credit or not quarto.doc.is_format("html") then
    return nil
  end
  local text = pandoc.utils.stringify(credit)
  if text == "" then
    return nil
  end
  local line = pandoc.Para({
    pandoc.Span({ pandoc.Str("Thumbnail") }, pandoc.Attr("", { "leap-thumb-credit-label" })),
    pandoc.Space(),
    pandoc.Str(text),
  })
  doc.blocks:insert(pandoc.Div({ line }, pandoc.Attr("", { "leap-thumb-credit" })))
  return doc
end
