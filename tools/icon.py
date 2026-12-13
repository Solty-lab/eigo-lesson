from PIL import Image, ImageDraw
S=2048; k=S/1024
im=Image.new('RGB',(S,S),'#1f7ae0'); d=ImageDraw.Draw(im)
def c(x,y,r,f): d.ellipse([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],fill=f)
def rr(x0,y0,x1,y1,r,f): d.rounded_rectangle([x0*k,y0*k,x1*k,y1*k],r*k,fill=f)
# soft sun
c(850,150,70,'#4b95e8')
# cheese cloud
Y='#ffc93c'
c(330,360,150,Y); c(520,270,190,Y); c(720,370,140,Y); rr(190,360,860,520,80,Y)
H='#e9a91c'
for x,y,r in [(450,330,34),(620,420,44),(320,430,24),(760,330,20),(560,210,18),(400,470,16)]: c(x,y,r,H)
# grass
d.rectangle([0,880*k,S,S],fill='#5cc46a')
# Mochi cat face
W='#ffffff'; O='#f2a65a'; K='#18202e'
d.polygon([(330*k,650*k),(370*k,500*k),(470*k,610*k)],fill=W)
d.polygon([(694*k,650*k),(654*k,500*k),(554*k,610*k)],fill=W)
d.polygon([(355*k,620*k),(375*k,545*k),(430*k,605*k)],fill=O)
d.polygon([(669*k,620*k),(649*k,545*k),(594*k,605*k)],fill=O)
d.ellipse([300*k,560*k,724*k,960*k],fill=W)
c(430,740,30,K); c(594,740,30,K); c(440,728,9,W); c(604,728,9,W)
d.polygon([(495*k,790*k),(529*k,790*k),(512*k,812*k)],fill='#f27a8a')
d.arc([462*k,792*k,514*k,842*k],10,170,fill=K,width=int(9*k))
d.arc([510*k,792*k,562*k,842*k],10,170,fill=K,width=int(9*k))
c(380,810,26,'#ffd0d6'); c(644,810,26,'#ffd0d6')
out='/mnt/project-files/english-ipa/site/'
big=im.resize((1024,1024),Image.LANCZOS); big.save(out+'icon-1024.png')
for n in (512,192,180): big.resize((n,n),Image.LANCZOS).save(out+f'icon-{n}.png')
print('ok')
