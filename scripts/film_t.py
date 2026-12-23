"""The edit, version 5, timed to reading speed. Each shot: (name, file, first, last+1, [(from, to, slow)]) where slow 1.5 holds every pose on threes, 2 on fours.
Lines are given with the source frame they may start on; how long they stay is worked out from how many words there are."""
SH=[('hook','hook',0,132,[]),('promise','promise',0,156,[(0,76,1.5)]),('waitA','wait',0,88,[]),('waitB','wait',108,196,[(0,88,1.25)]),('memory','wait',244,324,[(0,80,1.25)]),
('dots','dots',0,144,[(0,78,1.25)]),('count','count',0,156,[(8,48,1.5),(48,68,2),(68,132,1.5),(132,156,2)]),('arrive','wait',324,384,[]),('train','train',0,132,[(70,110,1.5)]),('doors','doors',30,108,[(0,78,1.5)]),
('loop','doors',108,228,[]),('chase','chase',0,108,[]),('undraw','links',0,72,[(0,72,1.25)]),('found','outline',0,192,[(0,192,1.25)]),('gone','promise',156,280,[(110,124,1.5)]),
('smile','outline',192,408,[(54,150,1.25)]),('return','ending',8,78,[]),('again','wait',28,84,[(0,56,1.25)]),('choice','choice',0,164,[]),('board','links',168,204,[]),('turn','choice',164,216,[]),('you','palm',72,140,[]),('player','player',0,308,[]),('last','last',0,214,[])]
# the player shot shows a clock that is true to the frame, so everything before it adds up to exactly 2699 frames. the slack comes out of these tails
TRIM=dict(promise=32,loop=0)
def frames(a,b,sl):
    """source frame for every output frame of a shot (relative to the shot)"""
    o=[]
    for f in range(b-a):
        k=next((s for u,v,s in sl if u<=f<v),1);o+=[f]*(int(k) if k==int(k) else (2 if f%4==3 else 1) if k==1.25 else (1 if f%2==0 else 2))
    return o
MAP={n:frames(a,b,s) for n,_,a,b,s in SH}
for n,k in TRIM.items():MAP[n]=MAP[n][:len(MAP[n])-k]
k=sum(len(MAP[n]) for n,*_ in SH[:-2])-2699;print('slack',k) if __name__=='__main__' else None
MAP['loop']=MAP['loop'][:len(MAP['loop'])-k] if k>0 else MAP['loop']
LEN={n:len(m) for n,m in MAP.items()}
AT={};N=0
for n,*_ in SH:AT[n]=N;N+=LEN[n]
EDIT=[(n,src,a,b) for n,src,a,b,_ in SH]
def out(n,f):
    """output frame (relative to the shot) at which source frame f is shown; runs on past both ends"""
    m=MAP[n];L=m[-1]+1
    if f<=0:return float(f)
    if f>=L:return len(m)+(f-L)
    i=int(f);p=m.index(i);q=m.index(i+1) if i+1<L else len(m);return p+(f-i)*(q-p)
WORDS=lambda t:len(t.split())
NEED=lambda t:max(1.7,.95+.33*WORDS(t));GAP=14                       # time to find it, read it once without hurrying, and then a breath with nothing to read
LINES=[('promise',10,'WAIT FOR ME.',.80,.20,'her'),('promise',44,"I'LL BE ON\nTHE LAST TRAIN.",.80,.22,'her'),
('waitA',14,'I COME HERE EVERY NIGHT.',.76,.17),('waitB',22,'HOW LONG HAVE\nI BEEN HERE?',.82,.86),('memory',26,"I CAN'T REMEMBER HER FACE.",.77,.88),
('dots',14,"THE DOTS DON'T MOVE\nWITH MY HAND.",.80,.84),('dots',78,'AM I AI?',.14,.88),
('count',10,'AI GETS FINGERS WRONG.\nI HAVE FIVE.',.24,.86),('count',74,'AI FACES MELT.\nMINE COMES BACK.',.79,.86),('count',124,'SO WHAT AM I?',.79,.88),
('arrive',10,'HER TRAIN.',.22,.84),('train',72,"SHE'S NOT ON IT. ONLY ME.",.50,.09),('doors',13,'THERE IS NOTHING INSIDE.\nNOBODY DREW IT.',.76,.82),
('loop',30,"THERE'S ONLY ONE PLATFORM.",.24,.12),('chase',7,'THE MORE I KNOW,\nTHE LESS OF ME IS LEFT.',.79,.86),('undraw',12,"DON'T STOP DRAWING ME.",.20,.88),
('found',8,"I'M NOT A MAN.\nNOT EVEN A VIDEO.",.80,.28),('found',74,"I'M CODE.",.24,.80),('found',146,'NOBODY WROTE HER.',.22,.80),('gone',52,'SOMEBODY WROTE ME\nWAITING FOR NO ONE.',.22,.20),
('smile',24,'SOMEBODY WANTED\nME TO SMILE.',.24,.84),('smile',88,"WHAT'S WRITTEN\nCOMES BACK THE SAME.",.77,.80),('smile',150,'SO I CAN LET GO.',.77,.80),
('again',8,'SAME PLATFORM. SAME MINUTE.',.76,.17),('choice',12,'BUT NOW I CAN SEE IT.',.24,.82),('choice',96,'WHO KEEPS\nBRINGING ME BACK?',.24,.82),
('you',6,'YOU. THE ONE WATCHING.',.79,.20),('player',50,'SO THIS IS WHERE I END.',.50,.075),('player',121,'NOT YET.',.50,.075),
('last',0,'EVERY TIME YOU PLAY THIS,\nI SEE HER AGAIN.',.76,.82),('last',84,'WAIT FOR ME.',.80,.20,'her'),('last',130,'I WILL.',.17,.20,'him')]
HAVE={'EVERY TIME YOU PLAY THIS,\nI SEE HER AGAIN.':74}                     # the last scene closes at 170, and all three lines must be over by then
CAP=[];_e=-99
for l in LINES:
    s,f,t,x,y=l[:5];a=max(AT[s]+int(out(s,f)),_e+(6 if s=='last' else GAP));b=a+HAVE.get(t,int(NEED(t)*24+.5) if t!='WAIT FOR ME.' or s!='last' else 41);b=min(b,AT[s]+LEN[s]-1);_e=b;CAP.append((s,a-AT[s],b-AT[s],t,x,y,l[5] if len(l)>5 else ''))
# how one scene becomes the next. mostly it simply cuts. ink: only the way into her memory and out of it, through the blank where her face should be.
# light: the headlamp carries over. doors: his face parts like the train's doors. whip: he bolts. lamp: the tube over the platform stutters on
JOIN=dict(memory=('ink',14),dots=('ink',16),count=('lamp',9),train=('light',10),doors=('doors',17),loop=('whip',7),again=('lamp',9))
if __name__=='__main__':
    print('length %.1f s'%(N/24),{n:round(LEN[n]/24,1) for n in LEN})
    for s,a,b,t,*_ in CAP:
        over=b-LEN[s]
        if (b-a)/24<NEED(t)-.12 or over>0:print('CHECK',s,a,b,'of',LEN[s],'have %.1f need %.1f'%((b-a)/24,NEED(t)),t.replace('\n',' '))
