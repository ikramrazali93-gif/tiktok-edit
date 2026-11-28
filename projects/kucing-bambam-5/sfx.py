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
def music(d=48.0, bpm=96):
    # gentle "unicorn" music bed (no licensed audio): pad + music-box arpeggio + soft bass + shaker,
    # chords C-G-Am-F, one bar each. The user can swap it for a trending sound in TikTok.
    beat=60/bpm; bar=4*beat; n=int(d*SR); x=np.zeros(n); tt_all=np.arange(n)/SR
    chords=[[261.63,329.63,392.00],[246.94,293.66,392.00],[220.00,261.63,329.63],[220.00,261.63,349.23]]
    roots=[130.81,98.00,110.00,87.31]
    nb=int(np.ceil(d/bar))
    for b in range(nb):
        c=chords[b%4]; r=roots[b%4]; o=int(b*bar*SR); L=min(int(bar*SR), n-o)
        if L<=0: break
        tt=np.arange(L)/SR
        env=np.minimum(1,tt/0.4)*np.minimum(1,(bar-tt)/0.3)
        pad=sum(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*1.003*tt)+0.25*np.sin(2*np.pi*f*2*tt) for f in c)
        x[o:o+L]+=pad*env*0.05
        for k in (0,2):                                   # bass on beats 1 and 3
            bo=o+int(k*beat*SR); bl=min(int(beat*1.8*SR), n-bo)
            if bl>0:
                bt=np.arange(bl)/SR; x[bo:bo+bl]+=np.sin(2*np.pi*r*bt)*np.exp(-bt*2.2)*np.minimum(1,bt*200)*0.22
        arp=[c[0]*2,c[1]*2,c[2]*2,c[1]*2,c[0]*4,c[2]*2,c[1]*2,c[2]*2]
        for k,f in enumerate(arp):                        # music-box 8ths
            ao=o+int(k*beat/2*SR); s=ding(f,0.7)*0.16
            al=min(len(s), n-ao)
            if al>0: x[ao:ao+al]+=s[:al]
        for k in range(8):                                # shaker on the off-8ths
            if k%2==1:
                so=o+int(k*beat/2*SR); sl=min(int(0.06*SR), n-so)
                if sl>0:
                    st=np.arange(sl)/SR; x[so:so+sl]+=np.diff(rng.standard_normal(sl+1))*np.exp(-st*70)*0.05
    fade=np.minimum(1,tt_all/1.0)*np.minimum(1,(d-tt_all)/1.5)
    return x*fade
save('music',music(d=32.0, bpm=118))  # bouncy bento bed: same generator, brisker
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
def neon():      # neon tube switching on: two quick ticking flickers, then a short electric hum that settles
    d=0.55; x=np.zeros(int(d*SR)); tt=t(d)
    for o in (0.0,0.07,0.12):
        i=int(o*SR); c=click()*0.8; x[i:i+len(c)]+=c[:len(x)-i]
    hum=(np.sin(2*np.pi*120*tt)+0.5*np.sin(2*np.pi*240*tt)+0.3*np.sign(np.sin(2*np.pi*60*tt)))*0.35
    env=np.where(tt<0.14,0,np.minimum(1,(tt-0.14)/0.03))*np.exp(-np.maximum(0,tt-0.17)*7)
    flick=1-0.6*(np.sin(2*np.pi*23*tt)>0.6)
    return x+hum*env*flick+hp(rng.standard_normal(len(tt)),0.3)*env*0.08
def blip():      # small synth blip for the neon signs: two quick square-ish notes
    x=np.zeros(int(0.22*SR))
    for o,f in ((0.0,1318.5),(0.07,1975.5)):
        tt=t(0.1); n=np.tanh(3*np.sin(2*np.pi*f*tt))*np.exp(-tt*35)
        i=int(o*SR); x[i:i+len(n)]+=n[:len(x)-i]
    return x
def zap():       # neon edge flicker for section changes: falling electric zap + crackle
    tt=t(0.4); f=1800*np.exp(-tt*9)+120
    z=np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-tt*8)
    cr=hp(rng.standard_normal(len(tt)),0.4)*(rng.random(len(tt))>0.97)*np.exp(-tt*10)
    return z*0.7+cr*0.8
save('neon',neon()); save('blip',blip()); save('zap',zap())
def tape():      # washi tape pulled off the roll and pressed down: a short sticky rip + a soft pat
    d=0.42; tt=t(d); n=rng.standard_normal(len(tt))
    rip=hp(lp(n,0.5),0.15)*(rng.random(len(tt))>0.55)*np.exp(-((tt-0.12)/0.09)**2)
    pat=np.sin(2*np.pi*np.cumsum(260*np.exp(-np.maximum(0,tt-0.3)*20)+90)/SR)*np.exp(-np.maximum(0,tt-0.3)*28)*(tt>0.3)
    return rip*1.2+pat*0.6
def flutter():   # paper card fluttering in: three soft airy flaps
    x=np.zeros(int(0.5*SR))
    for o,a in ((0.0,1.0),(0.09,0.8),(0.19,0.6)):
        n=int(0.08*SR); c=hp(lp(rng.standard_normal(n),0.2),0.05)*np.sin(np.pi*np.arange(n)/n)**2*a
        i=int(o*SR); x[i:i+n]+=c[:len(x)-i]
    return x
save('tape',tape()); save('flutter',flutter())
def mochi():     # squishy mochi "boing": a soft pitch-bend bounce for the bento tags landing
    tt=t(0.34); f=330+260*np.exp(-tt*16)*np.cos(2*np.pi*9*tt)
    body=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10)*np.minimum(1,tt*500)
    squish=lp(rng.standard_normal(len(tt)),0.1)*np.exp(-tt*30)*0.6
    return body+squish
def sakura():    # sakura petals drifting past: three soft high chimes over a breathy whoosh
    x=np.zeros(int(0.9*SR))
    for i,f in enumerate([1760,2349,2637]):
        s=ding(f,0.5)*0.5; o=int(i*0.11*SR); x[o:o+len(s)]+=s[:len(x)-o]
    return x+whoosh(0.9)*0.25
save('mochi',mochi()); save('sakura',sakura())
def crt():       # old TV switching on: a low thunk, a quick rising whine and a puff of static, for the screen tags
    tt=t(0.42)
    thunk=np.sin(2*np.pi*np.cumsum(140*np.exp(-tt*25)+55)/SR)*np.exp(-tt*28)
    whine=np.sin(2*np.pi*np.cumsum(6000+9000*np.minimum(1,tt/0.08))/SR)*np.exp(-tt*16)*0.12
    stat=hp(rng.standard_normal(len(tt)),0.35)*np.exp(-((tt-0.06)/0.05)**2)*0.55
    return thunk+whine+stat
def chan():      # VHS channel switch: dial click + a short burst of tape static, for the edge glitches
    tt=t(0.3); c=np.zeros(len(tt)); k=click(); c[:len(k)]+=k*0.9
    stat=hp(lp(rng.standard_normal(len(tt)),0.7),0.1)*np.exp(-((tt-0.11)/0.07)**2)*0.9
    return c+stat
def osd():       # on-screen-display beep for the small OSD signs: one square beep
    tt=t(0.11); return np.tanh(4*np.sin(2*np.pi*1560*tt))*np.minimum(1,tt*600)*np.exp(-np.maximum(0,tt-0.07)*80)
save('crt',crt()); save('chan',chan()); save('osd',osd())
def retro_music(d=24.0, bpm=92):
    # warm late-night VHS bed (no licensed audio): detuned lowpassed saw chords, soft sub bass, a lazy drum-machine
    # kick/snare and a gentle tape wobble. Chords Fmaj7-Em7-Dm7-Cmaj7, one bar each.
    beat=60/bpm; bar=4*beat; n=int(d*SR); x=np.zeros(n); ta=np.arange(n)/SR
    chords=[[174.61,220.00,261.63,329.63],[164.81,196.00,246.94,293.66],[146.83,174.61,220.00,261.63],
            [130.81,164.81,196.00,246.94]]
    roots=[87.31,82.41,73.42,65.41]
    wob=1+0.0025*np.sin(2*np.pi*0.7*ta)                  # tape wow
    for b in range(int(np.ceil(d/bar))):
        c=chords[b%4]; r=roots[b%4]; o=int(b*bar*SR); L=min(int(bar*SR), n-o)
        if L<=0: break
        tt=np.arange(L)/SR; w=wob[o:o+L]
        env=np.minimum(1,tt/0.25)*np.minimum(1,(bar-tt)/0.25)
        saw=sum(((f*w*tt)%1-0.5)+((f*1.006*w*tt)%1-0.5) for f in c)
        x[o:o+L]+=lp(saw,0.035)*env*0.12
        x[o:o+L]+=np.sin(2*np.pi*r*w*tt)*env*0.18
        for k in range(4):
            ko=o+int(k*beat*SR)
            if k in (0,2):
                kt=t(0.3); kk=np.sin(2*np.pi*np.cumsum(120*np.exp(-kt*30)+45)/SR)*np.exp(-kt*12)*0.5
            else:
                kt=t(0.25); kk=hp(rng.standard_normal(len(kt)),0.25)*np.exp(-kt*22)*0.18
            kl=min(len(kk), n-ko)
            if kl>0: x[ko:ko+kl]+=kk[:kl]
    hiss=hp(rng.standard_normal(n),0.4)*0.006            # faint tape hiss
    fade=np.minimum(1,ta/0.8)*np.minimum(1,(d-ta)/1.2)
    return (x+hiss)*fade
save('music',retro_music(d=24.0, bpm=92))   # overrides the earlier bed: this take's VHS look
