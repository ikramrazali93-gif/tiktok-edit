import numpy as np, wave, sys, os
SR=48000; out=sys.argv[1]; rng=np.random.default_rng(7)
def save(name,x):
    x=x/ (np.max(np.abs(x))+1e-9)*0.9
    st=np.stack([x,x],1)
    w=wave.open(os.path.join(out,name+'.wav'),'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
def t(d): return np.arange(int(d*SR))/SR
def lp(x,a):  # time-varying one-pole lowpass, a in (0,1]
    y=np.zeros_like(x); s=0.0
    a=np.broadcast_to(a,x.shape)
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def hp(x,a): return x-lp(x,a)
def whoosh(d=0.55, up=True):
    tt=t(d); n=rng.standard_normal(len(tt))
    env=np.sin(np.pi*tt/d)**2
    cut=np.linspace(0.02,0.35,len(tt)) if up else np.linspace(0.35,0.02,len(tt))
    cut=0.02+0.33*np.sin(np.pi*tt/d)
    return hp(lp(n,cut),0.01)*env
def pop():
    tt=t(0.12); f=900*np.exp(-tt*25)+180
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*30)
def ding(f0=1568,d=1.0):
    tt=t(d); x=sum(a*np.sin(2*np.pi*f0*m*tt)*np.exp(-tt*k) for a,m,k in [(1,1,4),(.5,2.01,6),(.3,3.02,9),(.2,4.2,12)])
    return x*np.minimum(1,tt*400)
def sparkle():
    x=np.zeros(int(0.9*SR))
    for i,f in enumerate([2093,2637,3136,4186]):
        s=ding(f,0.6)*0.6; o=int(i*0.07*SR); x[o:o+len(s)]+=s[:len(x)-o]
    return x
def impact():
    tt=t(0.7); f=90*np.exp(-tt*6)+40
    b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*5)
    n=lp(rng.standard_normal(len(tt)),0.08)*np.exp(-tt*18)*2
    return b+n
def riser(d=1.0):
    tt=t(d); f=200+1800*(tt/d)**2
    n=hp(lp(rng.standard_normal(len(tt)),0.05+0.4*tt/d),0.02)
    return (0.5*np.sin(2*np.pi*np.cumsum(f)/SR)*0.3+n)*(tt/d)**2
def zip_():
    d=0.55; x=np.zeros(int(d*SR)); tm=0.0; k=0
    while tm<d-0.01:
        c=hp(rng.standard_normal(int(0.004*SR)),0.3)*np.exp(-np.arange(int(0.004*SR))/60)
        o=int(tm*SR); x[o:o+len(c)]+=c[:len(x)-o]; tm+=0.03*np.exp(-k*0.06)+0.006; k+=1
    return x*np.linspace(0.6,1,len(x))
def click():
    tt=t(0.04); return hp(rng.standard_normal(len(tt)),0.4)*np.exp(-tt*200)+np.sin(2*np.pi*2500*tt)*np.exp(-tt*150)
def kaching():
    x=np.zeros(int(1.2*SR)); a=ding(2637,0.9); b=ding(3520,1.0)
    x[:len(a)]+=a; o=int(0.09*SR); x[o:o+len(b)]+=b[:len(x)-o]
    c=hp(rng.standard_normal(int(0.08*SR)),0.5)*np.exp(-np.arange(int(0.08*SR))/800)*0.5; x[:len(c)]+=c
    return x
def spray():
    d=0.7; tt=t(d); n=rng.standard_normal(len(tt))
    env=np.minimum(1,tt/0.015)*np.exp(-np.maximum(0,tt-0.35)*9)
    return hp(lp(n,0.6),0.25)*env
def bloop():
    tt=t(0.18); f=300+900*(tt/0.18)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/0.18)
save('spray',spray()); save('bloop',bloop())
save('whoosh',whoosh()); save('swish',whoosh(0.3)); save('pop',pop()); save('ding',ding())
save('sparkle',sparkle()); save('impact',impact()); save('riser',riser()); save('zip',zip_())
save('click',click()); save('kaching',kaching())
def puff():
    # soft cushion squish: short low-passed noise thump with a gentle pitch-down body
    tt=t(0.32); n=rng.standard_normal(len(tt))
    body=np.sin(2*np.pi*np.cumsum(180-90*(tt/0.32))/SR)*np.exp(-tt*14)
    air=lp(n,0.12)*np.exp(-tt*11)*1.6
    return 0.8*body+air
save('puff',puff())
def plop():
    # avocado seed "plop": quick pitch-drop blip with a short wet body
    tt=t(0.16); f=520*np.exp(-tt*22)+140
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*24)*np.minimum(1,tt*900)
def rustle():
    # leaf rustle: three soft band-passed noise flicks
    x=np.zeros(int(0.5*SR))
    for o in (0.0,0.11,0.24):
        n=int(0.12*SR); c=hp(lp(rng.standard_normal(n),0.35),0.08)*np.sin(np.pi*np.arange(n)/n)**2
        i=int(o*SR); x[i:i+n]+=c[:len(x)-i]
    return x
save('plop',plop()); save('rustle',rustle())
def stamp():
    # rubber-stamp "thunk": short low body + papery click for the slanted badges
    tt=t(0.22); body=np.sin(2*np.pi*np.cumsum(220*np.exp(-tt*18)+70)/SR)*np.exp(-tt*22)
    clk=hp(rng.standard_normal(len(tt)),0.35)*np.exp(-tt*120)*0.7
    return body+clk
def duo():
    # two-note "duo" chime (low banana note, then high eggplant note)
    x=np.zeros(int(0.7*SR)); a=ding(1047,0.5)*0.8; b=ding(1568,0.55)
    x[:len(a)]+=a; o=int(0.09*SR); x[o:o+len(b)]+=b[:len(x)-o]
    return x
save('stamp',stamp()); save('duo',duo())
def jelly():
    # jelly "boing-wobble" for the chunky 3D labels: pitch wobbles down like a bouncing jelly
    tt=t(0.4); f=420+160*np.sin(2*np.pi*11*tt)*np.exp(-tt*7)-120*tt
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)*np.minimum(1,tt*300)
def note():
    # music-box pluck for the floating notes (tain-tain-tain)
    x=np.zeros(int(0.8*SR))
    for i,f in enumerate([1319,1568,2093]):
        s=ding(f,0.5)*(0.7 if i<2 else 0.9); o=int(i*0.08*SR); x[o:o+len(s)]+=s[:len(x)-o]
    return x
def slice_():
    # knife "slice" for the watermelon-wedge wipe: bright noise sweep with a short tail
    tt=t(0.28); n=rng.standard_normal(len(tt)); env=np.sin(np.pi*np.minimum(1,tt/0.28))**3
    return hp(lp(n,0.25+0.5*tt/0.28),0.2)*env
save('jelly',jelly()); save('note',note()); save('slice',slice_())
def knock():   # two quick wooden knocks: a signboard landing
    x = np.zeros(int(0.32 * SR))
    for o in (0.0, 0.11):
        tt = t(0.12); f = 420 * np.exp(-tt * 18) + 260
        k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45) + hp(rng.standard_normal(len(tt)), 0.3) * np.exp(-tt * 90) * 0.4
        i = int(o * SR); x[i:i + len(k)] += k * (1.0 if o == 0 else 0.7)
    return x
save('knock', knock())
def shimmer():   # magic-wand glissando: fast rising music-box run + airy sparkle tail
    x=np.zeros(int(1.1*SR))
    for i,f in enumerate([1047,1319,1568,2093,2637,3136,4186]):
        s=ding(f,0.5)*(0.5+0.07*i); o=int(i*0.045*SR); x[o:o+len(s)]+=s[:len(x)-o]
    tt=t(1.1); air=np.diff(rng.standard_normal(len(tt)+1))*np.exp(-tt*5)*np.minimum(1,tt*40)*0.12
    return x+air
def twinkle():   # tiny two-note star twinkle for glitter stars
    x=np.zeros(int(0.5*SR)); a=ding(2637,0.35)*0.7; b=ding(3951,0.4)
    x[:len(a)]+=a; o=int(0.06*SR); x[o:o+len(b)]+=b[:len(x)-o]
    return x
save('shimmer',shimmer()); save('twinkle',twinkle())
def music(d=40.0, bpm=66):
    # soft lullaby bed (no licensed audio): 3/4 waltz at 66 bpm, warm pad + music-box melody + low bass on beat 1,
    # chords F-C-Dm-Bb (one bar each), a gentle original melody. The user can swap it for a trending sound.
    beat=60/bpm; bar=3*beat; n=int(d*SR); x=np.zeros(n); tt_all=np.arange(n)/SR
    chords=[[349.23,440.00,523.25],[261.63,329.63,392.00],[293.66,349.23,440.00],[233.08,293.66,349.23]]
    roots=[87.31,65.41,73.42,58.27]
    mel=[[880.0,783.99,698.46],[659.25,698.46,783.99],[698.46,659.25,587.33],[587.33,523.25,587.33]]
    nb=int(np.ceil(d/bar))
    for b in range(nb):
        c=chords[b%4]; r=roots[b%4]; o=int(b*bar*SR); L=min(int(bar*SR), n-o)
        if L<=0: break
        tt=np.arange(L)/SR
        env=np.minimum(1,tt/0.6)*np.minimum(1,(bar-tt)/0.5)
        pad=sum(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*1.004*tt) for f in c)
        x[o:o+L]+=pad*env*0.045
        bl=min(int(bar*0.9*SR), n-o)
        bt=np.arange(bl)/SR; x[o:o+bl]+=np.sin(2*np.pi*r*2*bt)*np.exp(-bt*1.6)*np.minimum(1,bt*150)*0.16
        for k,f in enumerate(mel[b%4] if (b//4)%2==0 else [c[0]*2,c[1]*2,c[2]*2]):   # music-box quarter notes
            ao=o+int(k*beat*SR); s=ding(f,1.1)*0.15
            al=min(len(s), n-ao)
            if al>0: x[ao:ao+al]+=s[:al]
    fade=np.minimum(1,tt_all/1.5)*np.minimum(1,(d-tt_all)/2.0)
    return x*fade
# (take 1's lullaby bed is not used here: music.wav is the tea-time bed below)
def page():      # paper page flick for the magazine page-turn accents
    tt=t(0.35); n=rng.standard_normal(len(tt))
    env=np.exp(-((tt-0.08)/0.06)**2)+0.5*np.exp(-((tt-0.17)/0.05)**2)
    return hp(lp(n,0.25),0.03)*env
def shutter():   # camera shutter: two clicks + a little noise, for the magazine-cover end card
    x=np.zeros(int(0.3*SR))
    for o,a in ((0.0,1.0),(0.09,0.7)):
        i=int(o*SR); c=click()*a; x[i:i+len(c)]+=c[:len(x)-i]
    tt=t(0.3); x+=hp(rng.standard_normal(len(tt)),0.2)*np.exp(-tt*40)*0.25
    return x
save('page',page()); save('shutter',shutter())

def chime():     # soft two-note night chime for the slim cards
    x=np.zeros(int(0.9*SR)); a=ding(1318.5,0.8)*0.6; b=ding(1760.0,0.8)*0.5
    x[:len(a)]+=a[:len(x)]; o=int(0.09*SR); x[o:o+len(b)]+=b[:len(x)-o]
    return x
def hush():      # airy soft whoosh for the edge-only "lampu tidur" dim
    tt=t(0.9); n=rng.standard_normal(len(tt))
    env=np.sin(np.pi*tt/0.9)**2
    return lp(n,0.05+0.08*np.sin(np.pi*tt/0.9))*env
save('chime',chime()); save('hush',hush())

def tink():      # porcelain teacup "tink": bright short ding pair with a tiny clink noise, for the doily cards
    x=np.zeros(int(0.7*SR)); a=ding(2349,0.5)*0.8; b=ding(3136,0.45)*0.5
    x[:len(a)]+=a; o=int(0.03*SR); x[o:o+len(b)]+=b[:len(x)-o]
    tt=t(0.03); c=hp(rng.standard_normal(len(tt)),0.5)*np.exp(-tt*300)*0.6; x[:len(c)]+=c
    return x
def bloom():     # garland accent: airy swell + three soft rising plucks (flowers opening at the corners)
    tt=t(0.9); air=lp(rng.standard_normal(len(tt)),0.04)*np.sin(np.pi*tt/0.9)**2*0.8
    x=air.copy()
    for i,f in enumerate([784,988,1175]):
        s=ding(f,0.5)*0.45; o=int((0.12+i*0.09)*SR); x[o:o+len(s)]+=s[:len(x)-o]
    return x
def teatime(d=45.0, bpm=84):
    # soft afternoon-tea bed (no licensed audio): 6/8 lilt at 84 bpm (dotted quarter), harp-like arpeggios over a
    # warm pad, G-Em-C-D, one bar each, a light original melody every other phrase. Swap for a trending sound if wanted.
    beat=60/bpm; eighth=beat/3; bar=6*eighth; n=int(d*SR); x=np.zeros(n); tt_all=np.arange(n)/SR
    chords=[[196.00,246.94,293.66],[164.81,196.00,246.94],[130.81,164.81,196.00],[146.83,185.00,220.00]]
    mel=[[587.33,659.25,587.33],[493.88,523.25,493.88],[523.25,587.33,659.25],[587.33,523.25,493.88]]
    nb=int(np.ceil(d/bar))
    for b in range(nb):
        c=chords[b%4]; o=int(b*bar*SR); L=min(int(bar*SR), n-o)
        if L<=0: break
        tt=np.arange(L)/SR
        env=np.minimum(1,tt/0.5)*np.minimum(1,(bar-tt)/0.4)
        pad=sum(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*f*2.003*tt) for f in c)
        x[o:o+L]+=pad*env*0.035
        arp=[c[0]*2,c[1]*2,c[2]*2,c[1]*2,c[2]*2,c[0]*4]
        for k,f in enumerate(arp):                       # harp-like plucks on every eighth
            ao=o+int(k*eighth*SR); s=ding(f,0.7)*np.exp(-np.arange(int(0.7*SR))/SR*3)*0.10
            al=min(len(s), n-ao)
            if al>0: x[ao:ao+al]+=s[:al]
        if (b//4)%2==1:                                   # melody on beats 1, 2 (dotted quarters) and the last eighth
            for k,(f,pos) in enumerate(zip(mel[b%4],[0,3,5])):
                ao=o+int(pos*eighth*SR); s=ding(f*2,0.9)*0.12
                al=min(len(s), n-ao)
                if al>0: x[ao:ao+al]+=s[:al]
    fade=np.minimum(1,tt_all/1.5)*np.minimum(1,(d-tt_all)/2.0)
    return x*fade
save('tink',tink()); save('bloom',bloom())
# (take 2's tea-time bed is not used here: music.wav is the bubbly bed below)

def bubpop():    # soap-bubble pop: tiny rising "bloop" with a wet click, for the bubble tags
    tt=t(0.16); f=600+1400*(tt/0.16)**0.6
    b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.minimum(1,tt/0.16))**1.5
    c=hp(rng.standard_normal(int(0.012*SR)),0.45)*np.exp(-np.arange(int(0.012*SR))/90)*0.6
    x=np.zeros(int(0.22*SR)); x[:len(b)]+=b; o=int(0.13*SR); x[o:o+len(c)]+=c[:len(x)-o]
    return x
def blub():      # edge "bubble drift": a cluster of soft blips rising in pitch + airy swell
    x=np.zeros(int(1.0*SR)); tt=t(1.0)
    x+=lp(rng.standard_normal(len(tt)),0.03)*np.sin(np.pi*tt/1.0)**2*0.5
    for i,(o,f0) in enumerate([(0.05,500),(0.16,640),(0.25,560),(0.36,760),(0.47,700),(0.58,900)]):
        d=0.12; u=t(d); f=f0+f0*1.2*(u/d)
        b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u/d)**2*(0.8-0.06*i)
        k=int(o*SR); x[k:k+len(b)]+=b[:len(x)-k]
    return x
def glint():     # pearly shimmer for the bubble cards and end card: soft bell pair + airy sparkle tail
    x=np.zeros(int(1.0*SR)); a=ding(1760,0.7)*0.6; b=ding(2637,0.8)*0.5
    x[:len(a)]+=a; o=int(0.07*SR); x[o:o+len(b)]+=b[:len(x)-o]
    tt=t(1.0); x+=hp(rng.standard_normal(len(tt)),0.3)*np.exp(-tt*6)*np.minimum(1,tt*60)*0.08
    return x
def bubbly(d=40.0, bpm=100):
    # soft bubbly bed (no licensed audio): 4/4 at 100 bpm, warm pad + light marimba-like plucks on the off-beats
    # and a little rising "bubble" figure every 2 bars; chords C-Am-F-G, one bar each. Swap for a trending sound.
    beat=60/bpm; bar=4*beat; n=int(d*SR); x=np.zeros(n); tt_all=np.arange(n)/SR
    chords=[[261.63,329.63,392.00],[220.00,261.63,329.63],[174.61,220.00,261.63],[196.00,246.94,293.66]]
    roots=[65.41,55.00,87.31,98.00]
    nb=int(np.ceil(d/bar))
    for b in range(nb):
        c=chords[b%4]; o=int(b*bar*SR); L=min(int(bar*SR), n-o)
        if L<=0: break
        tt=np.arange(L)/SR
        env=np.minimum(1,tt/0.4)*np.minimum(1,(bar-tt)/0.3)
        x[o:o+L]+=sum(np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*f*2.002*tt) for f in c)*env*0.03
        bl=min(int(bar*0.95*SR), n-o); bt=np.arange(bl)/SR
        x[o:o+bl]+=np.sin(2*np.pi*roots[b%4]*2*bt)*np.exp(-bt*2.2)*np.minimum(1,bt*150)*0.12
        for k in range(8):                                   # eighth-note plucks, accent on the off-beats
            ao=o+int(k*beat/2*SR); f=c[(k*2)%3]*(2 if k%2 else 4)
            s=ding(f,0.35)*np.exp(-np.arange(int(0.35*SR))/SR*9)*(0.10 if k%2 else 0.05)
            al=min(len(s), n-ao)
            if al>0: x[ao:ao+al]+=s[:al]
        if b%2==1:                                           # little rising "bubble" figure
            for j,f in enumerate([c[0]*4,c[1]*4,c[2]*4,c[0]*8]):
                ao=o+int((3*beat+j*0.07)*SR); s=ding(f,0.3)*0.05
                al=min(len(s), n-ao)
                if al>0: x[ao:ao+al]+=s[:al]
    fade=np.minimum(1,tt_all/1.5)*np.minimum(1,(d-tt_all)/2.0)
    return x*fade
save('bubpop',bubpop()); save('blub',blub()); save('glint',glint()); save('music',bubbly())
