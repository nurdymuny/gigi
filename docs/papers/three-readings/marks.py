"""Draw the two number lines. The labels are typeset by paper.tex."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Use a lazy font so this text-free graphic has no built-in font dependency.
pdfmetrics.registerFont(TTFont("Vera", "Vera.ttf"))
page = Canvas("marks.pdf", pagesize=(420, 52), invariant=True, initialFontName="Vera")
page.setTitle("Moving one mark")
page.setAuthor("Bee Rosa Davis")
for center, left in [(100, -1), (320, -1 / 3)]:
    page.setLineWidth(0.7)
    page.setStrokeColor(HexColor("#81878e"))
    page.line(center - 93, 27, center + 93, 27)
    for pos in [left, 0, 0.5, 1]:
        ink = HexColor("#006957" if pos < 0 else "#1f2328")
        page.setStrokeColor(ink)
        page.setFillColor(white if pos == 0 else ink)
        page.setLineWidth(1.15)
        page.circle(center + 84*pos, 27, 2.8, stroke=1, fill=1)
page.showPage()
page.save()
