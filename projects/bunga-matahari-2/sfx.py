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

# ---------------------------------------------------------------- "Poster vintaj 70an" sounds (bunga-matahari-2)
def svf(x, fc, q=4.0):
    # state-variable band-pass with a time-varying centre frequency (fc in Hz, array or scalar)
    fc = np.broadcast_to(fc, x.shape); y = np.zeros_like(x); lo = bp = 0.0; damp = 1.0 / q
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fc[i], SR / 6) / SR)
        hi = x[i] - lo - damp * bp; bp += f * hi; lo += f * bp; y[i] = bp
    return y
def saw(f, tt):
    ph = (f * tt) % 1.0
    return 2 * ph - 1
def wah():
    # wah-wah guitar chord swell (for the poster cards): a muted saw chord through a band-pass that opens and closes
    d = 0.75; tt = t(d)
    x = sum(saw(f, tt) for f in (146.83, 185.00, 220.00, 261.63, 329.63)) / 5
    fc = 450 + 1700 * np.sin(np.pi * np.minimum(1, tt / 0.55)) ** 1.5
    env = np.minimum(1, tt / 0.02) * np.exp(-np.maximum(0, tt - 0.35) * 7)
    return np.tanh(svf(x, fc, 5.0) * 3) * env
def clav():
    # funky clavinet double pluck (for the tags): bright pulse notes with a fast decay
    x = np.zeros(int(0.42 * SR))
    for o, f in ((0.0, 587.33), (0.12, 880.0)):
        tt = t(0.28); p = np.sign(np.sin(2 * np.pi * f * tt) + 0.4) * 0.5 + np.sin(2 * np.pi * 2 * f * tt) * 0.3
        s = lp(p, 0.05 + 0.5 * np.exp(-tt * 30)) * np.exp(-tt * 14) * np.minimum(1, tt * 900)
        i = int(o * SR); x[i:i + len(s)] += s[:len(x) - i] * (1.0 if o == 0 else 0.8)
    return x
def swirl():
    # phaser-style air swirl (for the rainbow-arc edge accents)
    d = 0.8; tt = t(d); n = rng.standard_normal(len(tt))
    fc = 500 + 2600 * (0.5 - 0.5 * np.cos(2 * np.pi * tt / d * 1.5))
    env = np.sin(np.pi * tt / d) ** 2
    return svf(n, fc, 3.0) * env
def tom():
    # three-note roto-tom fill, high to low
    x = np.zeros(int(0.5 * SR))
    for k, (o, f) in enumerate(((0.0, 260), (0.08, 200), (0.16, 150))):
        tt = t(0.3); s = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-tt * 30))) / SR) * np.exp(-tt * 13)
        s += hp(rng.standard_normal(len(tt)), 0.3) * np.exp(-tt * 70) * 0.25
        i = int(o * SR); x[i:i + len(s)] += s[:len(x) - i]
    return x
def vibe():
    # vibraphone two-note "ting" with a slow tremolo (soft lines + end card)
    x = np.zeros(int(1.0 * SR))
    for o, f in ((0.0, 880.0), (0.1, 1318.5)):
        tt = t(0.85); s = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 9)) * np.exp(-tt * 3.5)
        s *= (1 + 0.35 * np.sin(2 * np.pi * 5.5 * tt)) * np.minimum(1, tt * 600)
        i = int(o * SR); x[i:i + len(s)] += s[:len(x) - i]
    return x
def groovy(d=40.0, bpm=96):
    # warm 70s soul/funk bed (original, no licensed audio): 96 bpm in D dorian, Dm9 | G9 vamp for 4 bars then
    # Fmaj7 | Em7 | Dm9 | G9; soft kick, snare on 2 and 4 with a ghost note, swung 8th hats, an electric-piano chord
    # stab pattern, a syncopated round bass, a muted wah "chk" on the off-beats from the 2nd phrase, tape warmth and
    # a little vinyl crackle. The user can swap it for a trending sound.
    beat = 60 / bpm; bar = 4 * beat; n = int(d * SR); x = np.zeros(n); tt_all = np.arange(n) / SR
    prog = [([146.83, 174.61, 220.00, 261.63, 329.63], 73.42), ([196.00, 246.94, 293.66, 349.23, 440.00], 98.00)] * 2 + \
           [([174.61, 220.00, 261.63, 329.63], 87.31), ([164.81, 196.00, 246.94, 293.66], 82.41),
            ([146.83, 174.61, 220.00, 261.63, 329.63], 73.42), ([196.00, 246.94, 293.66, 349.23, 440.00], 98.00)]
    def put(o, s, g=1.0):
        if o >= n or o < 0: return
        l = min(len(s), n - o); x[o:o + l] += s[:l] * g
    kt = t(0.3); kick = np.sin(2 * np.pi * np.cumsum(48 + 80 * np.exp(-kt * 30)) / SR) * np.exp(-kt * 10) * 0.55
    st = t(0.22); snare = (hp(rng.standard_normal(len(st)), 0.25) * np.exp(-st * 22) * 0.5 +
                           np.sin(2 * np.pi * 190 * st) * np.exp(-st * 30) * 0.35) * 0.32
    ht = int(0.05 * SR); hat = hp(rng.standard_normal(ht), 0.6) * np.exp(-np.arange(ht) / 500) * 0.05
    ot = int(0.22 * SR); ohat = hp(rng.standard_normal(ot), 0.55) * np.exp(-np.arange(ot) / 3500) * 0.035
    def ep(fs, dur):
        tt = t(dur); s = np.zeros(len(tt))
        for f in fs:
            s += np.sin(2 * np.pi * f * tt + 1.1 * np.exp(-tt * 7) * np.sin(2 * np.pi * f * tt))
        return s * np.exp(-tt * 1.6) * np.minimum(1, tt * 300) * np.minimum(1, (dur - tt) / 0.05) * 0.022
    def bass(f, dur):
        tt = t(dur); s = np.sin(2 * np.pi * f * tt) + 0.18 * np.sin(2 * np.pi * 2 * f * tt)
        return np.tanh(s * 1.4) * np.exp(-tt * 2.5) * np.minimum(1, tt * 400) * np.minimum(1, (dur - tt) / 0.02) * 0.16
    chk_cache = {}
    def chk(fs):
        key = tuple(fs)
        if key not in chk_cache:
            tt = t(0.09); s = sum(saw(f * 2, tt) for f in fs) / len(fs)
            chk_cache[key] = svf(s, 700 + 1500 * np.exp(-tt * 25), 4.0) * np.exp(-tt * 40) * 0.05
        return chk_cache[key]
    sw = 0.08 * beat                                                    # 8th-note swing
    nb = int(np.ceil(d / bar))
    for b in range(nb):
        o = b * bar; fs, root = prog[b % len(prog)]
        for k in range(4):                                              # drums
            put(int((o + k * beat) * SR), hat)
            put(int((o + (k + 0.5) * beat + sw) * SR), hat, 0.7)
        put(int(o * SR), kick); put(int((o + 1.75 * beat) * SR), kick, 0.6); put(int((o + 2.5 * beat) * SR), kick, 0.9)
        put(int((o + beat) * SR), snare); put(int((o + 3 * beat) * SR), snare); put(int((o + 3.75 * beat) * SR), snare, 0.25)
        put(int((o + 3.5 * beat + sw) * SR), ohat)
        for at, dur in ((0, 1.2), (1.75, 0.5), (2.5, 1.3)):              # electric-piano stabs
            put(int((o + at * beat) * SR), ep(fs, dur * beat))
        for at, mul, dur in ((0, 1, 1.0), (1.5, 2, 0.4), (2.0, 1, 0.45), (2.75, 1.5, 0.5), (3.5, 1, 0.45)):   # bass
            put(int((o + at * beat) * SR), bass(root * mul, dur * beat))
        if b >= 4:
            for k in range(4):
                put(int((o + (k + 0.5) * beat + sw) * SR), chk(fs))
    x = np.tanh(x * 1.6) / 1.6                                          # tape warmth
    cr = np.zeros(n); idx = rng.integers(0, n, int(d * 9)); cr[idx] = rng.uniform(-1, 1, len(idx)) * 0.05
    x += cr + np.diff(rng.standard_normal(n + 1)) * 0.0015              # vinyl crackle + hiss
    fade = np.minimum(1, tt_all / 1.0) * np.minimum(1, (d - tt_all) / 2.0)
    return x * fade
save('wah', wah()); save('clav', clav()); save('swirl', swirl()); save('tom', tom()); save('vibe', vibe())
save('music', groovy())
