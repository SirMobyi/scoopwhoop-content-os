"""Writes the test-cut recipes in render/edits/. Run from content-os/. The kit rules each one follows are in formats/<id>/spec.yaml."""
import json,pathlib
RAW='assets/placeholders/video/stage_solo.mp4'   # drawn players from render/make_stage.py, never shoot footage: these cuts ship with the public repo
DUO='assets/placeholders/video/stage_duo.mp4'
K='assets/drive/files/'; BW=K+'biddingwar/Assects/02 SFX/'; GW=K+'guesswho/Assets/'; LT=K+'leavetheroom/Assects/'; V='assets/placeholders/video/'
NOTE='TEST EDIT with placeholder footage and wording. Not for publishing.'
def save(n,d):
    for x in d['shots']:
        if x['src']==RAW and n in ('bidding-war','guess-the','leave-the-room'): x['src']=DUO
    pathlib.Path(f'render/edits/{n}.json').write_text(json.dumps({'note':NOTE,**d},indent=1,ensure_ascii=False))
def sh(i,d,z=1,f=None,**k):
    f=f or (.5,.34 if z==1 else .41 if z<1.8 else .43)
    return _sh(i,d,z,f,**k)
def _sh(i,d,z,f,**k): return {'src':RAW,'in':i,'dur':d,'zoom':z,'focus':list(f),**k}
W,S,C=1,1.45,1.9
# Guess Who
shots=[sh(21.6,1.4,1,pixelate=[408,320,400,288]),sh(39.5,1.2,1,pixelate=[408,320,400,288]),sh(62.6,1.6,W),sh(64.4,2.0,S),sh(69.8,1.4,W),sh(72,1.8,C),sh(75,1.6,S),sh(78.0,2.0,W),sh(82,1.4,S),sh(86.5,1.6,C),sh(94.2,1.6,W),sh(96,3.6,S)]
save('guess-who',dict(format='guess-who',shots=shots,
 media=[{'file':GW+'01_Logos/GuessWho_Wordmark_Overlay_1080x1920.png','at':0,'end':2.6},{'file':GW+'04_Graphics/Timer/Timer_Countdown_1-30_to_0-00_25fps_Alpha.mov','at':2.6,'end':17.6},{'file':GW+'04_Graphics/Timer/Timer_Countdown_1-30_to_0-00_25fps_Alpha.mov','at':17.6,'end':18.1,'in':15.4,'freeze':True},{'file':GW+'04_Graphics/Confetti/Confetti_Burst_3s_25fps_Alpha.mov','at':17.6,'end':20.6}],
 graphics=[{'template':'frame','at':0,'end':21.2}]+[{'template':'frame','subtitle':x,'at':a,'end':b} for x,a,b in (('Placeholder hook',.4,2.4),('Actor hai?',2.8,4.1),('Actor nahi hai',4.4,6.0),('Zinda hai?',9.5,10.8),('Zinda nahi hai',11.2,12.8),('Fictional character?',16.1,17.5))],
 sounds=[{'file':GW+'03_SFX/SFX_01_Intro_Sting.wav','at':0,'db':-8,'dur':2.6,'fade':.5},{'file':GW+'03_SFX/SFX_02_Timer_Start_Hit.wav','at':2.6,'db':-8},{'file':GW+'03_SFX/SFX_03_Correct_Guess_Confetti.wav','at':17.6,'db':-6}],fade_out=1.0,dialogue_db=0))
# Bidding War: one full lot, then the closing cards
b=dict(template='board',edition='Edition name',budget_left='NAME A: ₹20',budget_right='NAME B: ₹16',team_left='',team_right='')
g=[{**b,'at':0,'end':1.2,'subtitle':'next naam sunno'},{**b,'at':1.2,'end':2.4,'team_right':'1. Pick one','hero':'../../assets/placeholders/prateek.jpg','hero_name':'HERO NAME','hero_box':'inset(0% 26% 49% 21%)','subtitle':'yeh lo'}]
t=2.4
for n in range(1,6): g.append({**b,'at':t,'end':t+.64,'hero_name':'HERO NAME','bid':f'₹{n}'}); t=round(t+.64,2)
g+=[{**b,'at':t,'end':t+.8,'hero_name':'HERO NAME','bid':'₹5'},{**b,'at':t+.8,'end':t+2.4,'budget_left':'NAME A: ₹15','spend_left':'–₹5','team_left':'1. Hero name','team_right':'1. Pick one'},{**b,'at':t+2.4,'end':t+3.4,'budget_left':'NAME A: ₹15','subtitle':'sahi kharida'},
 {'template':'moment','look':'sold','at':t+.8,'end':t+2.4,'motion':'stamp','pivot':[540,1390]}]
e=round(t+3.4,2); g+=[{**b,'at':e,'end':e+1.6,'budget_left':'NAME A: ₹2','budget_right':'NAME B: ₹2'},{'template':'moment','look':'tiebreaker','line':'₹2 vs ₹2 · ONE SPOT LEFT','at':e,'end':e+1.6,'motion':'pop','pivot':[540,1400]},{**b,'at':e+1.6,'end':e+2.8,'budget_left':'NAME A: ₹0','budget_right':'NAME B: ₹1'},{**b,'at':e+2.8,'end':e+4,'budget_left':'NAME A: ₹0','budget_right':'NAME B: ₹1','team_left':'1. Hero name','team_right':'1. Pick one'},{'template':'moment','look':'end','at':e+1.6,'end':e+4,'motion':'pop','pivot':[540,1400]}]
L,R,H=(.38,.29),(.62,.29),(.5,0)
shots=[sh(62.6,1.2,1.5,H),sh(70,1.2,1)]+[sh(20+3*i,.64,2.2,(L,R)[i%2]) for i in range(5)]+[sh(82,.8,1.5,H),sh(84,1.6,1),sh(86.5,1.0,2.2,R),sh(40,1.6,1,(.5,.389),push=3),sh(94.2,1.2,1.5,H),sh(96,1.2,1)]
save('bidding-war',dict(format='bidding-war',shots=shots,graphics=g,dialogue_db=0,sounds=[{'file':BW+'processed/title_swoosh.wav','at':1.0,'db':-15}]+[{'file':BW+f'processed/bid_{n}.wav','at':round(2.4+.64*(n-1),2),'db':-10} for n in range(1,6)]+[{'file':BW+'generated/sold_C_gameshow.wav','at':round(t+.8,2),'db':-15}]))
# Guess the ___: the live clock runs, the other is paused; amber flash = pass, green = correct
g=[{'template':'clue','look':'plain','at':0,'end':.8},{'template':'clue','look':'plain','time_left':'00:30','state_left':'paused','time_right':'00:30','state_right':'paused','at':.8,'end':1.8},{'template':'title','topic':'MOVIE','at':.8,'end':1.8}]; A,B=30,30; t=1.8; fl=[]
def row(clue,who,secs,end,sub=''):
    global A,B,t
    for s in range(secs):
        st=lambda v,live:('danger_' if v<5 else '')+('live' if live else 'paused')
        last=s==secs-1; d=1.0
        g.append({'template':'clue','look':'tv','clue':clue,'time_left':f'00:{A:02d}','state_left':st(A,who=='A').replace('danger_paused','danger_paused'),'time_right':f'00:{B:02d}','state_right':st(B,who=='B'),'subtitle':sub if last else '','pen_left':'-2' if last and end=='pass' and who=='A' else '','at':round(t,2),'end':round(t+d,2)})
        t=round(t+d,2)
        if who=='A': A-=1
        else: B-=1
    if end=='pass':
        if who=='A': A-=2
        else: B-=2
    a0=round(t-.4,2); fl.append((a0,end))   # the flash lands on the answer, then the turn passes
    if end=='wrong': g.append({'template':'flash','look':'wrong','at':a0,'end':round(a0+.2,2)})
    else: g.extend({'template':'flash','look':end+s,'at':round(a0+x,2),'end':round(a0+y,2)} for s,x,y in (('',0,.08),(' a1',.08,.14),(' a2',.14,.2),(' a3',.2,.26),(' a4',.26,.32)))
row('SHLY','A',3,'ok','Sholay'); row('DDLJ','B',3,'ok','DDLJ'); row('LGN','A',3,'pass','Pass.'); A,B=4,9; row('DN','A',4,'wrong','Don?')
end=round(t+1.2,2); g.append({'template':'clue','look':'tv','clue':'DN','time_left':'00:00','state_left':'danger_live','time_right':'00:09','state_right':'paused','at':t,'end':end})
T=(.5,0); g+=[{'template':'winner','look':f'n{i+1}','at':round(end+.08*i,2),'end':round(end+.08*(i+1),2)} for i in range(5)]+[{'template':'winner','look':'','at':round(end+.4,2),'end':round(end+2.4,2)}]
shots=[sh(21.6,.8,S,T),sh(62.6,1,1.6,T)]+[sh(64+2.1*i,d,z,T) for i,(d,z) in enumerate(((1.6,1.3),(1.4,1.4),(1.6,1.3),(1.4,1.4),(1.6,1.3),(1.4,1.4),(2,1.3),(2,1.4),(1.2,1.3)))]+[sh(22,2.4,1.5,T)]
for s in shots[1:-1]: s.update(zoom=1,drop=300)   # one camera: the shot slides down so the face sits between the screen and the clocks
shots[1]['drop']=150
g=[x for x in g if x['template']=='flash']+[x for x in g if x['template']!='flash']   # glow goes under the logo and clocks
save('guess-the',dict(format='guess-the',media=[{'file':GW+'04_Graphics/Confetti/Confetti_Burst_3s_25fps_Alpha.mov','at':end,'end':end+2.4}],shots=shots,graphics=g,dialogue_db=0,sounds=[{'file':BW+'Bidding War SFX/pop.wav','at':.8,'db':-12}]+[{'file':'assets/sfx_standins/'+{'ok':'ding','pass':'bonk','wrong':'buzzer'}[e]+'.wav','at':a,'db':-10} for a,e in fl]+[{'file':GW+'03_SFX/SFX_03_Correct_Guess_Confetti.wav','at':end,'db':-9}]))
# Leave the Room
q=dict(template='frame',baseline='First thing\n*named*',baseline_by='— Name')
g=[{'template':'frame','look':'intro','at':0,'end':1.0},{'template':'frame','look':'mid','at':1.0,'end':2.2,'subtitle':'toh baseline kya hai'},{**q,'look':'mid','at':2.2,'end':4.6,'subtitle':'yeh hai baseline'},{**q,'item':'Second\n*thing*','item_by':'— Name','at':4.6,'end':7.4,'subtitle':'ab agla'},{**q,'item':'Third\n*thing*','item_by':'— Name','at':7.4,'end':9.0},{**q,'look':'exit','item':'Third\n*thing*','item_by':'— Name','at':9.0,'end':9.44},{**q,'item':'Third\n*thing*','item_by':'— Name','at':9.44,'end':10.6},{**q,'item':'Third\n*thing*','item_by':'— Name','at':10.6,'end':12.4,'subtitle':'main toh chala'}]
shots=[sh(21.6,1.0,1.2,T),sh(62.6,1.2,1.2,T),sh(64,1.2,1.4,T),sh(70,1.2,1.2,T),sh(72,1.4,1.4,T),sh(75,1.4,1.2,T),sh(78,1.6,1.4,T),sh(82,1.6,1.2,T),sh(86.5,1.8,1.4,T)]
save('leave-the-room',dict(format='leave-the-room',shots=shots,graphics=g,dialogue_db=0,media=[{'file':LT+'04_Graphics/LTR Exit flash.png','at':9.0,'end':9.44},{'file':LT+'04_Graphics/LTR Title sign exit wiggle.mov','at':9.0,'end':9.44},{'file':LT+'04_Graphics/LTR Title card intro 1s v2.mov','at':0,'end':1.0}],
 sounds=[{'file':LT+'03_Audio/Stock originals/whoosh_a.wav','at':0,'db':-14,'dur':1},{'file':'assets/sfx_standins/leave_sting.wav','at':9.0,'in':.8,'db':-5,'dur':1.2,'fade':.44}]+[{'file':'assets/sfx_standins/logo_ting.wav','at':a,'db':-14} for a in (2.2,4.6,7.4)]+[{'file':LT+'03_Audio/Stock originals/music_carefree_piano.wav','at':1.0,'db':-26,'dur':11.4,'fade':.6}]))
# News label: one uncut clip, label on from first frame to last, no animation (DgfH-6NPN8w and DghVZqUI5HJ, watched 16 Dec 2026)
LB=dict(template='label',label='Two-line label\ngoes right here',label_pad='30',text='Placeholder explainer that runs four lines\nlong, so the spacing over a moving clip\ncan be checked against the two live posts\nwe measured.',credit='credits: IG |@placeholder')
save('news-label',dict(format='news-label',shots=[{'src':V+'cabin.webm','in':56.5,'dur':9,'box':[0,739,1080,588]}],graphics=[{**LB,'look':'strip','at':0,'end':9}],dialogue_db=-6))
save('news-label-over',dict(format='news-label',shots=[{'src':V+'cabin.webm','in':57,'dur':9,'pan':.2}],graphics=[{**LB,'look':'over','logo_top':'56','top':'277','at':0,'end':9}],dialogue_db=-6))
# ___ Core, reel form: long clips split by a 0.6 s black gap that drops the title and keeps the logo (DgNhxtePcqf)
F=V+'festival.webm'; m=lambda i,d,p=.5:{'src':F,'in':i,'dur':d,'pan':p}; SLIDE=19; K0={'src':'black','dur':.6}
shots=[m(24,3.6),K0,m(13,4.0,.8),K0,m(32,3.8),K0,m(46,4.2,.6)]; g=[]; t=0
for s in shots:
    g.append({'template':'title','look':'over reel'+(' gap' if s is K0 else ''),'title':'Music Fest *Core*','at':round(t,2),'end':round(t+s['dur'],2)}); t+=s['dur']
save('core',dict(format='core',size=[1080,1350],shots=shots,graphics=g,dialogue_db=-4))
# ___ Core, carousel form: every slide is its own uncut clip with the title and a credit (Dg7jTimmHQY: 17 clips, 7 to 60 s)
save('core-slide',dict(format='core',size=[1080,1350],shots=[m(SLIDE,7,.5)],graphics=[{'template':'title','look':'over','title':'Music Fest Core','credit':'credits: IG|@placeholder','cap_y':'1044','at':0,'end':8}],dialogue_db=-4))
# Drunk Opinion: hook, question card, colour while talking, black and white while thinking, SW end card (Dgwl-mZI__d, Dg0I4-2vA-f)
P='../../assets/placeholders/'; o=lambda a,b,**k:{'template':'opinion-frame','at':a,'end':b,**k}
shots=[sh(62.6,2.2,S),sh(64.8,1.6,W,bw=True),sh(70,3,W),sh(73,2.2,S),sh(75.2,1.8,C,bw=True),sh(78,2.8,W),sh(82,2.2,S),{'src':'black','dur':1.2}]
save('original-opinion',dict(format='original-series',shots=shots,graphics=[o(0,2.2,subtitle='Placeholder hook line'),o(2.2,3.8),o(3.8,6.2,question='Placeholder question runs<br>over three lines, the way<br>the live cards do?'.replace('<br>','\n')),o(6.2,9,subtitle='and the answer starts here'),o(9,10.8),o(10.8,13.2,subtitle='then the punchline.'),o(13.2,15.8),o(15.8,17,look='end')],dialogue_db=0))
# Public Announcements: disc logo, blue-edged caps, 30-second box that only shows while someone is on the box (Dg7c5RFIOdx)
F2=V+'festival2.webm'; n=lambda i,d,p=.5,**k:{'src':F2,'in':i,'dur':d,'pan':p,**k}; a=lambda x,y,**k:{'template':'announcements-frame','at':x,'end':y,**k}
shots=[n(5,2),n(20,3),n(35,1.4,bw=True),n(50,3),n(65,2.6),n(80,2)]
save('original-announcements',dict(format='original-series',shots=shots,graphics=[a(0,2,subtitle='Placeholder hook')]+[a(2+i,3+i,count=str(30-i),subtitle=('First line of it','then the next bit','and the turn')[i]) for i in range(3)]+[a(5,6.4)]+[a(6.4+i,7.4+i,count=str(27-i),subtitle=('Someone else now','says one thing','in caps')[i]) for i in range(3)]+[a(9.4,12,subtitle='Reaction from the host'),a(12,14,subtitle='Last word')],dialogue_db=-6))
# SW Cafe presents Casual Jams: landscape, multi-camera, song lower third at each new song, next-week card (DgaZ4qRvdcD, 466 s)
j=lambda x,y,**k:{'template':'jams','at':x,'end':y,**k}; J=lambda i,d:{'src':F,'in':i,'dur':d}
save('original-jams',dict(format='original-series',size=[1920,1080],shots=[J(24,3),J(13,3),J(32,3.4),J(46,3),J(2,2.6),J(56,3)],graphics=[j(0,3,look='opening'),j(3,6),j(6,10,look='song-on',song='Song name here',film='Film name, 2007'),j(10,12.4),j(12.4,15,look='song-on',song='Second song',film='Another film, 2008'),j(15,18,look='next',photo=P+'stage.jpg')],dialogue_db=-4))
