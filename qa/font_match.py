"""Find the closest Google font to text in a reference screenshot.
usage: .venv/bin/python qa/font_match.py [sample ...]     (no names = all samples)
Each sample is one line of text in a saved reference. Every candidate is rendered with the same words, both are split into
words, and each word is compared as a shape. Letter-spacing is solved separately, so a tight-tracked font is not penalised.
shape = mean overlap of the word shapes (1.0 = identical), width = candidate word width / reference word width at equal height."""
import sys, subprocess, pathlib, html, numpy as np
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent; OUT=R/'out/font-match'; OUT.mkdir(parents=True,exist_ok=True)
SANS="""Plus Jakarta Sans|Inter|Lexend|Lexend Deca|Figtree|Public Sans|Hanken Grotesk|Schibsted Grotesk|Onest|Golos Text|Instrument Sans|Bricolage Grotesque|Atkinson Hyperlegible|Atkinson Hyperlegible Next|Radio Canada|Radio Canada Big|Anek Latin|Mukta|Hind|Rethink Sans|Parkinsans|Work Sans|DM Sans|Manrope|Outfit|Sora|Urbanist|Albert Sans|Be Vietnam Pro|Red Hat Text|Red Hat Display|Rubik|Karla|Nunito Sans|Open Sans|Noto Sans|Source Sans 3|IBM Plex Sans|Libre Franklin|Archivo|Montserrat|Poppins|Mulish|Barlow|Space Grotesk|Epilogue|Readex Pro|Gantari|Wix Madefor Display|Wix Madefor Text|Geologica|Funnel Sans|Funnel Display|SUSE|Host Grotesk|Reddit Sans|Geist|Afacad|Ysabeau Office|Commissioner|Sofia Sans|Familjen Grotesk|Bai Jamjuree|Sarabun|Kumbh Sans|Questrial|Jost|Prompt|Kanit|Mona Sans|Hubot Sans|TikTok Sans|Google Sans|Google Sans Flex|Roboto|Roboto Flex|Assistant|Heebo|Asap|Signika|Encode Sans|Overpass|Cabin|Catamaran|Maven Pro|Ubuntu Sans|Nunito|Quicksand|Golos UI|Inclusive Sans|Gabarito|Livvic|Spline Sans|Uncut Sans|Andika|Hedvig Letters Sans|Vazirmatn|Alexandria|Chivo|Pontano Sans|Tajawal|Cairo|Almarai|Noto Sans Display|Stack Sans Text|Stack Sans Headline|Special Gothic|Merriweather Sans|Fira Sans|PT Sans|Lato|Raleway|Zalando Sans|Zalando Sans SemiExpanded|Zalando Sans Expanded|Momo Trust Sans|Momo Trust Display|Science Gothic|Elms Sans|Vend Sans|Cal Sans|Asta Sans|Ancizar Sans|National Park|Sansation|Stack Sans Notch|Bricolage Grotesque|Afacad Flux|Anybody|Hanken Grotesk|Anek Devanagari|Baloo 2|Mukta Vaani|Noto Sans Devanagari|Pathway Extreme|Ysabeau|Ysabeau Infant|Sen|Syne|Varta|Darker Grotesque|Metrophobic|Murecho|M PLUS 1|M PLUS 2|Zen Kaku Gothic New|Noto Sans JP|BIZ UDPGothic|Pretendard|Nanum Gothic|Gothic A1|IBM Plex Sans Devanagari|Finlandica|Mada|Harmattan|Niramit|Krub|K2D|Athiti|Chakra Petch|Anuphan|Noto Sans Thai|Bakbak One|Rubik|Sintony|Average Sans|Carlito|Arimo|Albert Sans|Reem Kufi|Lexend Exa|Lexend Giga|Tenor Sans|Actor|Gothic A1|Istok Web|Scada|Didact Gothic|Duru Sans|Armata|Ruda|Nobile|Hind Madurai|Martel Sans|Palanquin|Yantramanav|Sarala|Oxygen|Basic|ABeeZee|Mulish|Inria Sans|Aleo|Atma|Imprima|Convergence|Shanti|Puritan|Telex|Voltaire|Ruluko|Monda|Share|Cambay|Ek Mukta|Biryani|Khula|Sniglet|Encode Sans Semi Expanded|Encode Sans Expanded|Archivo SemiExpanded|Instrument Sans|Nokora|Kantumruy Pro|Battambang|Noto Sans KR|Sunflower|Open Runde|Wittgenstein|Parkinsans""".split('|')
COND="""Bebas Neue|Oswald|Anton|League Gothic|Antonio|Fjalla One|Pathway Gothic One|Barlow Condensed|Roboto Condensed|Big Shoulders Display|Teko|Staatliches|Six Caps|Sofia Sans Extra Condensed|Saira Extra Condensed|Saira Condensed|Fira Sans Extra Condensed|Archivo Narrow|Smooch Sans|Anton SC|Squada One|Khand|Pragati Narrow|Yanone Kaffeesatz|Mohave|Bahianita|Francois One|Alumni Sans|Sofia Sans Condensed|BenchNine|Norwester|Oswald|Economica|Homenaje""".split('|')
SERIF="""Instrument Serif|Playfair Display|Playfair|Bodoni Moda|Abril Fatface|DM Serif Display|Bigilla|Gloock|Chonburi|Libre Bodoni|Libre Caslon Condensed|Noto Serif Display|Oranienbaum|Old Standard TT|Prata|Rufina|Young Serif|Gupter|Bitter|Newsreader|Fraunces|Cormorant|Bellefair|Cormorant Garamond|Cormorant SC|Cinzel|Frank Ruhl Libre|Suranna|Vidaloka|Yeseva One|Roboto Serif|Source Serif 4|Literata|Playfair Display SC|Domine|PT Serif|Tinos|Libre Baskerville|Bona Nova|Gilda Display|Limelight|Sorts Mill Goudy|IM Fell Double Pica|Amiri|Antic Didone|Gowun Batang|Trirong|Unna|Arapey|Buenard|Hahmlet|Gelasio|Shippori Mincho|Noto Serif|Big Shoulders|Rozha One|Elsie|Elsie Swash Caps|Bentham|Fanwood Text|Quattrocento|Cantata One|Port Lligat Slab""".split('|')
DISP="""Baloo 2|Lilita One|Luckiest Guy|Passion One|Bowlby One|Bowlby One SC|Titan One|Chango|Sigmar One|Rowdies|Londrina Solid|Carter One|Paytone One|Fredoka|Grandstander|Dela Gothic One|Boogaloo|Bangers|Chewy|Changa One|Bungee|Knewave|Coiny|Modak|Mochiy Pop One|Darumadrop One|Protest Strike|Protest Guerrilla|Rammetto One|Skranji|Lalezar|Jua|Dongle|Black Han Sans|Do Hyeon|Concert One|Fugaz One|Racing Sans One|Alfa Slab One|Patua One|Baloo Bhai 2|Baloo Da 2|Mitr|Chelsea Market|Galindo|Slackey|Sansita One|Sansita|Archivo Black|Dangrek|Poetsen One|Gasoek One|Bagel Fat One|Rubik Mono One|Barriecito|Gorditas|Irish Grover|Freckle Face|Ranchers|Spicy Rice|Bakbak One|Potta One|Reggae One|RocknRoll One|Secular One|Viga|Squada One|Kavoon|Oi|Climate Crisis|Anton|Tilt Warp|Chicle|Salsa|Matemasie|Sour Gummy|Winky Sans|Winky Rough|Honk|Cherry Bomb One|Dynapuff|Madimi One|Mouse Memoirs|Original Surfer|Oleo Script|Alkatra|Shantell Sans|Itim|Delius Unicase|Chau Philomene One|Averia Sans Libre|Suez One|Bevan|Wendy One|Seymour One|Nosifer|Erica One|Piedra|Caesar Dressing|Ribeye|Ceviche One|Trade Winds|New Rocker|Stalinist One|Germania One|Denk One|Sarpanch|Share|Nova Flat|Alata|Amaranth|Magra|Acme|Palanquin Dark|Hammersmith One|Marvel|Kdam Thmor Pro|Sniglet""".split('|')
B='formats/bau-carousel/references/'; N='formats/news-label/references/DgfH-6NPN8w_DghVZqUI5HJ_top.jpg'; M='formats/meme-stacked/references/caption-crops_6-posts.jpg'
P='formats/paneer/references/Dg7olwwmOBZ_Dg5fPijGLaa_covers.jpg'; F='formats/faceoff-carousel/references/Df4sF-zD35t_s1-s2.jpg'; SUB=B+'DgfdgniGE8P_DgagicCCJz0_subline-chip.jpg'
# name: (image, box in image px, which pixels are text, words, pool, weights)
T=(0,-.02,-.035,-.05,-.07)   # letter-spacing in em, tried only where the live text is visibly tight
S={
 'bau-headline':   (B+'Dg9loU5GJFr_s1_cover.jpg',(50,750,760,808),'yellow','STAR-STUDDED TRAILER OF SRK',COND,(400,700),(50,750,700,808),T),
 'bau-headline-2': (SUB,(60,148,760,224),'yellow','OF WATCHING TEST CRICKET.',COND,(400,600,700),None,T),
 'bau-body':       (B+'DgnQAX3GFgI_s3_body.jpg',(30,748,700,781),'white','it explores trauma, grief, and companionship through',SANS,(400,500,600),None),
 'bau-subline':    (SUB,(230,243,600,280),'white','GG is giving me BT now',SANS,(400,500,600),None),
 'bau-kicker':     (SUB,(180,602,640,648),'white','Karan Johar Is Leaving',SANS,(600,700,800),None),
 'label':          (N,(60,448,640,489),'dark','DESPERATE MEASURES',SANS,(600,700,800),None),
 'label-text':     (N,(50,194,730,230),'white','threatened to assault an electric-shuttle',SANS,(300,400,500),None),
 'meme':           (M,(190,60,620,99),'white','whatever this kind of',SANS,(600,700,800),None),
 'faceoff-title':  (F,(36,90,362,126),'blue','DHONI VS KOHLI',DISP,(400,700,800),None),
 'faceoff-stat':   (F,(440,84,760,116),'blue','INTERNATIONAL',SANS,(700,800,900),None),
 'faceoff-sub':    (F,(20,135,380,160),'dark','A full comparison of their careers.',SANS,(600,700,800),None),
 'faceoff-value':  (F,(720,325,780,355),'dark','562',DISP,(400,700,800),None),
 'listicle':       (P,(430,596,770,638),'white','DISCOVERED AN ARTIST',SERIF,(400,600,700),None,T),
 'paneer':         (P,(10,500,252,590),'yellow','PANEER',COND,(400,600,700),None,T),
 'paneer-blurb':   (P,(24,672,310,690),'white',"From men's bikinis to Himesh Reshammiya,",SANS,(400,500,600),None),
 'listicle-bar':   (P,(490,689,712,707),'white',"Here's Where To Start Listening >>",SANS,(400,500,600),None),
}
LOCAL={'JUST Sans':{200:'JUSTSansExLight',300:'JUSTSansLight',400:'JUSTSansRegular',500:'JUSTSansMedium',600:'JUSTSansSemiBold',700:'JUSTSansBold'},'CookConthic':{400:'CookConthic'}}   # the brand book's own fonts, in assets/fonts
FACE=''.join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url('file://{R}/assets/fonts/{n}.otf')}}" for f,d in LOCAL.items() for w,n in d.items())
def mask(im,kind,up):
    im=im.convert('RGB').resize((im.width*up,im.height*up),Image.LANCZOS); a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    if kind=='white': v=np.minimum(np.minimum(r,g),b); return v>150
    if kind=='yellow': return (r>150)&(g>140)&(b<160)&(r-b>60)
    if kind=='blue': return (b>165)&(r<130)
    return (r+g+b)<230
def words(m,n):
    """tight mask -> list of n word masks (split at the n-1 widest column gaps), plus the line mask"""
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    if len(xs)<5: return None
    m=m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; c=m.any(0); gaps=[]; s=None
    for x,v in enumerate(c):
        if not v and s is None: s=x
        elif v and s is not None: gaps.append((x-s,s,x)); s=None
    if len(gaps)<n-1: return None
    g=sorted(sorted(gaps,reverse=True)[:n-1],key=lambda t:t[1]); cuts=[0]+[v for t in g for v in t[1:]]+[m.shape[1]]
    return m,[m[:,cuts[i]:cuts[i+1]] for i in range(0,len(cuts),2)]
def rs(m,w,h): return np.asarray(Image.fromarray((m*255).astype('uint8')).resize((max(w,1),max(h,1)),Image.BILINEAR))>127
def run(name):
    img,box,kind,text,pool,wts,alt,*tr=S[name]; tr=tr[0] if tr else (0,); box=alt or box
    ref=words(mask(Image.open(R/img).crop(box),kind,4),len(text.split()))
    if not ref: print(name,'reference text could not be split'); return
    rm,rw=ref; H=rm.shape[0]; Image.fromarray((~rm*255).astype('uint8')).save(OUT/f'{name}_ref.png')
    pool=list(LOCAL)+list(pool) if not ONLY else list(LOCAL); wts=tuple(dict.fromkeys(wts+((500,600,700) if ONLY else ())))
    cands=[(f,w,ls) for f in dict.fromkeys(pool) for w in wts for ls in tr if f not in LOCAL or w in LOCAL[f]]; res=[]; RH=200; PER=60; pages=[]
    for p in range(0,len(cands),PER):
        ch=cands[p:p+PER]; q=OUT/f'_{name}_{p}.html'
        links=''.join('' if f in LOCAL else f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f.replace(" ","+")}:wght@{w}&display=block">' if w!=400 else f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f.replace(" ","+")}&display=block">' for f,w,ls in ch)
        rows=''.join(f'<div style="height:{RH}px;font:{w} 100px/200px \'{f}\',monospace;font-synthesis:none;letter-spacing:{ls}em;white-space:nowrap;overflow:hidden">{html.escape(text)}</div>' for f,w,ls in ch)
        q.write_text(f'<!doctype html><meta charset="utf-8"><meta name="canvas" content="3600x{RH*len(ch)}">{links}<style>{FACE}*{{margin:0}}body{{background:#fff;color:#000;padding-left:10px}}</style>{rows}'); pages.append((q,ch))
    subprocess.run(['node',str(R/'render/shoot.mjs')]+[str(q) for q,_ in pages],check=True,capture_output=True,timeout=550)
    for q,ch in pages:
        a=np.asarray(Image.open(q.with_suffix('.png')).convert('L'))<128
        for i,(f,w,ls) in enumerate(ch):
            c=words(a[i*RH:(i+1)*RH],len(rw))
            if not c: continue
            cm,cw=c; k=H/cm.shape[0]; ious=[]; wr=[]
            for x,y in zip(rw,cw):
                wr.append(y.shape[1]*k/x.shape[1]); z=rs(y,x.shape[1],H); ious.append((z&x).sum()/max((z|x).sum(),1))
            res.append((float(np.mean(ious)),float(np.mean(wr)),cm.shape[1]*k/rm.shape[1],f,w,ls))
        q.unlink(); q.with_suffix('.png').unlink()
    res.sort(key=lambda t:-(t[0]-0.35*abs(np.log(t[1]))))
    print(f'\n{name}  "{text}"'); seen=set(); fam={}
    for t in res:
        if t[:3] in seen or fam.get(t[3],0)>1: continue
        seen.add(t[:3]); fam[t[3]]=fam.get(t[3],0)+1; print(f'   shape {t[0]:.3f}  word width {t[1]:.3f}  line width {t[2]:.3f}  {t[3]} {t[4]} spacing {t[5]}em')
        if len(seen)>=7: break
ONLY='--brand' in sys.argv   # --brand: score only the brand book's fonts
if __name__=='__main__':
    for n in ([a for a in sys.argv[1:] if a[0]!='-'] or S): run(n)
