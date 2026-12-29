-- Use the same Matplotlib figure as SVG online and vector PDF in LaTeX.
function Image(image)
  if FORMAT:match('latex') then
    image.src = image.src:gsub('%.svg$', '.pdf')
    return image
  end
end
