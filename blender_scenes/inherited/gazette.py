"""Local typesetting for the paper on the desk. Text only. No copied article or raster source."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
import subprocess

root=Path(__file__).resolve().parents[1]
fonts.registerFont(TTFont('Masthead',str(root/'assets/UnifrakturMaguntia-Book.ttf')))
for name,file in [('Old','GARA'),('OldB','GARABD'),('OldI','GARAIT'),('Head','timesbd'),('Body','times')]:
    fonts.registerFont(TTFont(name,'C:/Windows/Fonts/'+file+'.ttf'))
pdf=root/'checks/imposition.pdf'
W,H=992,1260
page=Canvas(str(pdf),pagesize=(W,H))
page.setFillGray(.065)
page.setStrokeGray(.079)

def text(x,y,f,size,lines):
    page.setFont(f,size)
    page.drawCentredString(x,H-y,lines)
def rule(x,y,x2,y2,width=.8):
    page.setLineWidth(width)
    page.line(x,H-y,x2,H-y2)
def frame(x,y,w,h,weight=1):
    page.setLineWidth(weight)
    page.rect(x,H-y-h,w,h)

text(W*.5,99,'Masthead',89,'The Backlund Post')
rule(30,21,962,21,1.42)
rule(33,127,959,127,2.3)
rule(33,131,959,131)
for x,label in [(115,'No.  12,638.'),(496,'THE   MORNING   EDITION.'),(871,'ONE   PENNY.')]:
    text(x,149,'OldB',14.6,label)
rule(33,156,959,156,.78)
rule(33,159,959,159,1.88)
for x in (258,568,761):
    rule(x,169,x,H-29,.87)

frame(270,179,286,203,2.4)
frame(274,183,278,195,.72)
for x in (279,547):
    for y in (189,373):page.circle(x,H-y,1.7,stroke=1,fill=1)
text(413,212,'OldB',24.9,'PRIVATE INQUIRIES')
rule(344,222,482,222,.79)
text(413,243,'OldI',18,'Persons missing.    Property recovered.')
text(413,267,'Body',14.1,'Communications received in strict confidence.')
text(413,300,'Head',23.7,'15,  MINSK  STREET.')
text(413,321,'OldB',14.2,'B A C K L U N D')
rule(345,334,481,334,.68)
text(413,359,'OldI',16,'Call in the forenoon or apply by letter.')

articles=[
('THE RIVER MAIL.',"""The first packet from the western landing came in with the tide yesterday morning, carrying the mail and a quantity of tea. She reported poor visibility below the bridge. The master said that the sound of the bells could be heard long before the lights were seen.
The new landing stage comes into use on Monday. Passengers for the south bank may obtain tickets at the office adjoining the steps. Fares remain as before. Parcels for the early boat must be left at the office before six o’clock.
A second vessel will be kept in readiness on market days. The company have agreed to provide a covered walk from the booking office to the river."""),
('LOST AND FOUND.',"""A small black portmanteau with brass fittings was left in a first class carriage on the evening service. The owner may have the same on giving a description of its contents at the office of the station master.
Lost on Thursday, between the river stairs and the public gardens, a gold watch key with a short chain of fine workmanship. A reward will be paid on its return to this office."""),
('AT THE EXCHANGE.',"""There was a fair attendance at the opening. Dealers in coal reported a steady demand from the northern works. Prices of flour and sugar were unchanged. Two cargoes of timber were entered at the lower docks in the afternoon.
Applications for space in the winter sale will be received until noon on Friday. Goods intended for inspection must be marked with the name of the exhibitor."""),
('THE GREAT CLOCK.',"""The keeper of the clock reports that the small difference observed in the time of the morning bell was due to a worn pin in the striking train. A new piece has been fitted by the makers and the clock is again in good order.
The public are asked to keep clear of the west porch while repairs to the stonework are in progress."""),
('THE RAILWAY.',"""An additional train will leave the southern terminus at a quarter past eight each morning except on Sundays. It will call at the principal stations and connect with the river steamer. Passengers carrying heavy luggage are advised to arrive in good time.
The iron roof over the new platform is nearly complete. The glazing will be finished before the end of the month. Work on the footbridge is to begin next week."""),
('THE LENDING LIBRARY.',"""The winter reading room is now open to subscribers daily from nine until seven. Among the gifts acknowledged by the committee are a set of maps of the coast and two volumes on the history of the city.
Readers are requested to bring their cards on the first visit. Books on loan may be returned at the desk by the north entrance."""),
('LODGINGS.',"""To be let, a sitting room and bedroom on the first floor of a quiet house within easy reach of the railway. Morning sun. Attendance and linen included. Apply by letter, enclosing references, to the publisher.
Wanted by a clerk, furnished apartments on the north bank, with breakfast and the use of a writing table. Terms moderate."""),
('THE WINTER FOG.',"""A heavy bank of fog descended upon the lower reaches of the river before dawn. Several vessels lay at anchor until the channel was clear. Traffic over the bridges was slow, and lamps remained lit in the streets until nearly ten.
No delay of consequence was reported at the railway offices. A light wind set in from the west by midday and the sky cleared towards evening."""),
('SALES BY AUCTION.',"""On Friday next, by order of the executors, the whole of the contents of a house lately occupied by a gentleman going abroad. The effects include a fine rosewood desk, two bookcases, a dinner service and several framed engravings.
The rooms will be open for inspection from eleven on the previous day. Catalogues can be had from the auctioneer."""),
('THE CONCERT ROOM.',"""A performance of chamber music will be given on Saturday evening in aid of the widows and children of the river pilots. Places may be secured at the hall. The doors will open at half past six and the music will begin promptly at seven.
The committee have arranged for a late omnibus to meet the audience at the close of the entertainment."""),
('NOTICES.',"""Letters intended for publication should be sent to the editor by the last post. The name and address of the writer must be supplied in all cases. Advertisements for the city edition are received at the front counter until eight in the evening.
Annual subscriptions may be paid at the main office or through any authorised news agent."""),
('STREET LIGHTING.',"""The commissioners met yesterday to consider the placing of a further line of lamps along the road to the river. Several householders spoke in favour of the scheme. The matter was referred to the surveyor for an estimate.
It is proposed to light the first section as soon as the necessary pipes have been laid.""")]
def column(x,w,y,items,size):
    lead=size*1.09
    for index in items:
        title,body=articles[index]
        if y>H-90:break
        text(x+w/2,y+18,'Head',min(18,(w-7)/fonts.stringWidth(title,'Head',1)),title)
        rule(x+w*.34,y+26,x+w*.66,y+26,.72)
        y+=44
        for paragraph in body.splitlines():
            words=paragraph.split()
            indent=size
            while words:
                if y>H-28:return
                line=[words.pop(0)]
                while words and fonts.stringWidth(' '.join(line+[words[0]]),'Body',size)<w-indent:line.append(words.pop(0))
                ink=' '.join(line)
                row=page.beginText(x+indent,H-y)
                row.setFont('Body',size)
                if words and len(line)>1:row.setWordSpace((w-indent-fonts.stringWidth(ink,'Body',size))/(len(line)-1))
                row.textOut(ink)
                page.drawText(row)
                indent=0
                y+=lead
        y+=10
        rule(x+w*.279,y,x+w*.721,y,.68)
        y+=12
column(33,215,176,[0,3,8],13.9)
column(270,286,399,[1,6,10],14.65)
column(579,171,176,[4,7,9],13.1)
column(772,187,176,[2,5,11],13.1)
for x,y,w,title,lines in [
        (33,996,215,'TEA & COFFEE.',('A fresh consignment','from the southern ports.','Sold in sealed canisters.','THE ARCADE, No. 4.')),
        (270,1012,286,'THE NIGHT PACKET',('FOR THE UPPER REACHES','Leaving on Wednesday, at eight.','Cabins may be secured at the pier.','No charge for small parcels.')),
        (579,958,171,'LAMPS.',('Oil, wicks and glass','of every description.','Repairs undertaken.','WHOLESALE','AND RETAIL.')),
        (772,888,187,'A GOOD WATCH',('for the traveller.','Silver and gold cases.','Every movement tested.','WORK GUARANTEED.','Keys, chains, seals.','ESTABLISHED','OVER FIFTY YEARS.'))]:
    h=1223-y
    frame(x,y,w,h,1.26)
    frame(x+4,y+4,w-8,h-8,.68)
    text(x+w*.5,y+44,'OldB',min(29,(w-21)/fonts.stringWidth(title,'OldB',1)),title)
    rule(x+.24*w,y+59,x+.76*w,y+59,1.28)
    for i,line in enumerate(lines):
        face='OldI' if i==0 else 'OldB'
        text(x+w*.5,y+93+(h-127)*i/(len(lines)-1),face,min(19,(w-25)/fonts.stringWidth(line,face,1)),line)
rule(33,H-22,959,H-22,1.27)
page.save()
subprocess.run(['pdftoppm','-png','-singlefile','-gray','-scale-to','5056',str(pdf),str(root/'assets/Post')],check=True)
