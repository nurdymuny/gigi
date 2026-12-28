"""Typeset the exact piecewise-linear weights in the note. No signal data."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

c = Canvas(str(Path(__file__).with_name("windows.pdf")), pagesize=(478, 120),
           invariant=1, pageCompression=1)
c.setTitle("A compensated shear window and its primitive")
c.setAuthor("Bee Rosa Davis")
ink, teal, red, gray = [HexColor(x) for x in ("#17242c", "#00665f", "#984127", "#a1aaae")]
for x, heading in [(115, "Weight on shear"), (363, "Primitive (subtract its news integral)")]:
    c.setFont("Times-Bold", 11)
    c.setFillColor(ink)
    c.drawCentredString(x, 106, heading)
    c.setStrokeColor(gray)
    c.setLineWidth(0.5)
    for i in range(-2,3):
        c.setDash([2,2])
        c.line(x+i*44,20,x+i*44,94)
        c.setDash([])
        c.setFont("Times-Roman", 9)
        c.drawCentredString(x+i*44,8,["-2U","-U","0","U","2U"][i+2])
    c.setLineWidth(0.6)
    c.line(x-106,57,x+106,57)
    c.drawRightString(x-93,83,"+1" if x==115 else "+U")
    c.drawRightString(x-93,25,"-1" if x==115 else "-U")
    c.setLineWidth(1.9)
    for i,j in [(-2,-1),(-1,0),(0,1),(1,2)]:
        if x==115:
            y=z=1 if i in (-1,0) else -1
            c.setStrokeColor(teal if y==1 else red)
        else:
            y,z=[0,-1,0,1,0][i+2:i+4]
            c.setStrokeColor(teal if i in (-1,0) else red)
        c.line(x+44*i,57+29*y,x+44*j,57+29*z)
    c.setStrokeColor(ink)
    c.setLineWidth(1.2)
    for sign in [-1,1]:
        c.line(x+88*sign,57,x+106*sign,57)
c.showPage()
c.save()
