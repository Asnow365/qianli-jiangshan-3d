"""《松间清响》 • A thirty-second miniature in C gong.

All voices, the landscape and the valley reflections are synthesized here.
The marked bend intervals are measured in semitones. No samples required.
"""
from pathlib import Path

import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
N = 30 * SR
TAU = 2 * np.pi
rng = np.random.default_rng(1113)
mix = np.zeros((N, 2))
clock = np.arange(N) / SR


def times(duration):
    return np.arange(round(duration * SR)) / SR


def shape(x):
    return .5 - .5 * np.cos(np.pi * np.clip(x, 0, 1))


def noise(lo, hi, n):
    sos = butter(3, [lo, hi], btype='bandpass', fs=SR, output='sos')
    a = sosfilt(sos, rng.normal(size=n))
    return a / max(.0001, np.std(a))


def add(at, signal, pan=0):
    i = round(at * SR)
    n = min(len(signal), N-i)
    mix[i:i+n] += signal[:n, None] * np.sqrt([.5-.5*pan, .5+.5*pan])


def hz(note):
    pitch = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9}[note[0]]
    return 440 * 2 ** ((pitch + 12 * (int(note[1])+1) - 69) / 12)


def qin(at, note, level, slide=0., harmonic=False):
    # Attack, bridge noise, tension release and a left-hand slide after plucking.
    f = hz(note)
    t = times(4.9 if f < 150 else 3.65)
    finger = shape((t-.205)/.38)
    pitch = slide*finger + .046*np.exp(-t*26)
    pitch += .046*np.sin(TAU*(4.2*t+.16*t*t)) * shape((t-.31)/.71) * bool(slide)
    ph = TAU * f/SR * np.cumsum(2**(pitch/12))
    voice = np.zeros_like(ph)
    point = rng.uniform(.112, .165)
    for k in range(1, 5 if harmonic else 11):
        strength = np.sin(np.pi * k * point) / (k**1.52 * np.sin(np.pi*point))
        if harmonic and k > 1:
            strength *= .21
        # A short, lower soundboard resonance below the bright initial partials.
        ratio = k*np.sqrt(1 + .000148*(k*k-1))
        rate = .83 + .0021*f + .17*k + .025*k*k
        if harmonic:
            rate *= .66
        voice += strength * np.sin(ph*ratio+.21*k) * np.exp(-rate*t)
    voice += .052*noise(1450, 5900, len(t))*np.exp(-112*t)
    if slide:
        voice += .0061*noise(390, 1810, len(t))*np.sin(np.pi*finger)
    voice *= shape(t/.0032) * shape((t[-1]-t)/.34)
    add(at, level*voice, .25 if harmonic else rng.uniform(-.37,-.13))


def xiao(at, note, dur, level, grace=0.):
    # A soft jet, breath fluctuation and a shallow falling release.
    t = times(dur)
    f = hz(note)
    air = noise(1, 9, len(t))
    pitch = grace*(1-shape(t/.116)) - .145*np.exp(-24*t) + .012*air
    pitch += .074*np.sin(TAU*(4.6*t+.09*t*t))*shape((t-.17)/.35)
    pitch -= .18*shape((t-dur+.17)/.17)
    ph = TAU*f/SR*np.cumsum(2**(pitch/12))
    jet = np.sin(ph)+.158*np.sin(2*ph+.26)+.065*np.sin(3*ph+.53)
    jet += .034*np.sin(4*ph+.71)+.028*noise(830, 3900, len(t))
    jet += .081*noise(540, 1680, len(t))*np.exp(-t*17)
    jet *= shape(t/min(dur*.22,.13))*shape((dur-t)/min(dur*.38,.28))
    add(at, level*(1+.036*air)*jet, .19)


def bird(at, dur, pitches, pan, gain):
    t = times(dur)
    f = np.interp(t/dur, [0,.35,.78,1], pitches)
    phase = TAU/SR*np.cumsum(f+24*np.sin(TAU*32*t))
    call = np.sin(phase)+.157*np.sin(phase*2+.24)
    add(at, gain*call*shape(t/.024)*shape((dur-t)/.064), pan)


# Two short phrases from the pines, answered on the far bank.
for a,p,k,l in [(.24,.58,1,.018),(2.57,-.4,.82,.011),(10.08,-.47,.91,.012),
                (21.73,.72,1.22,.013),(23.45,-.46,.75,.008)]:
    bird(a,.18,np.array([2140,2810,2410,2170])*k,p,l)
    bird(a+.225,.132,np.array([2140,2480,2890,2780])*k,p-.08,l*.87)
    if p>0:
        bird(a+.48,.23,np.array([2710,2460,1960,1910])*k,p+.05,l*.71)

# Water village, the approach to the bridge, and two crossings.
for event in [
    (.64,'C3',.121),(.88,'G3',.073),(1.52,'D4',.10,2),
    (2.73,'G3',.078),(3.02,'D3',.103),(3.81,'A3',.088,-2),
    (5.24,'D4',.069),(5.57,'E4',.067),(5.97,'G2',.144),
    (6.16,'D3',.117),(6.74,'G3',.076),(7.6,'A3',.089),
    (8.39,'E4',.083),(8.65,'D4',.06),(9.01,'A2',.111),
    (9.13,'E3',.062),(10.42,'D4',.089,-2),(11.3,'G3',.073),
    # Lift toward the high summit, then leave a space for falling water.
    (11.88,'C3',.107),(12.29,'G3',.092),(12.54,'A3',.081),
    (13.06,'C4',.083),(13.57,'D4',.076,2),(14.48,'G3',.077),
    (14.69,'C4',.074),(14.82,'D4',.071),(14.94,'E4',.075),
    (15.03,'C2',.144),(15.16,'G2',.106),(15.31,'C3',.096),
    (16.69,'G3',.074),(17.43,'E3',.082),(17.93,'A2',.104),
    (19.69,'D4',.074),(20.12,'E4',.066),(20.41,'G4',.058),
    # The descending answer. The last two tones are open strings.
    (21.07,'D3',.112),(21.37,'A3',.083),(22.4,'E4',.091,-2),
    (23.54,'G3',.074),(24.08,'C3',.121),(24.27,'G3',.061),
    (25.64,'D4',.068,-2),(26.98,'C2',.096),(27.25,'G2',.062),
    (27.57,'C3',.087),
]:
    qin(*event)

for at,note,level in [(4.63,'G4',.046),(7.23,'D5',.037),(15.6,'G4',.04),
                      (18.67,'A4',.032),(23.19,'G4',.038),(27.98,'C5',.035)]:
    qin(at, note, level, harmonic=True)

for event in [
    (3.46,'G4',.95,.053,-2),(4.25,'E4',.57,.048),(4.7,'D4',1.48,.058),
    (6.28,'E4',.58,.061,-2),(6.74,'G4',.86,.063),(7.49,'A4',1.15,.059),
    (8.49,'G4',1.32,.057),(11.67,'D4',.83,.055),(12.38,'E4',.98,.061),
    (13.24,'G4',.96,.059,-3),(14.04,'A4',1.01,.07),(14.92,'C5',1.29,.069,-3),
    (16.08,'A4',.52,.058),(16.47,'G4',1.88,.064),
    (21.28,'G4',1,.049),(22.05,'E4',.74,.047),(22.62,'D4',1.21,.055),
    (24.24,'G4',.71,.043),(24.83,'E4',.75,.045),(25.4,'D4',1.61,.047),
    (26.86,'C4',2.12,.045),
]:
    xiao(*event)

# Early reflections cross the river. Later reflections diffuse into mountain air.
dry = mix.copy()
for i in (0,1):
    for delay,gain in [(.039,.082),(.079,.071),(.154,.045)]:
        n = int((delay+.009*i)*SR)
        mix[n:,i] += gain*dry[:-n,1-i]
    t = times(2.8)
    ir = noise(180, 4400, len(t))*np.exp(-2.41*t)*shape((t-.048)/.096)
    ir /= np.linalg.norm(ir)
    mix[:,i] += .155*fftconvolve(dry.mean(axis=1), ir)[:N]

# Close water and a broader hiss that builds only beside the falls.
rush = shape((clock-17.22)/1.11)*shape((21.74-clock)/1.64)
for i in (0,1):
    bank = .72+.17*np.sin(1.27*clock+i)+.11*np.sin(2.93*clock-.8*i)
    mix[:,i] += .0037*noise(116,520,N)*bank
    mix[:,i] += .0027*noise(615,2660,N)*bank*(1-.49*shape((clock-23)/3))
    mix[:,i] += rush*(.007*noise(95,1300,N)+.004*noise(1450,5400,N))

mix *= (shape(clock/.46)*shape((30-clock)/1.43))[:,None]
mix = np.tanh(mix*2.25)
Path('demo').mkdir(exist_ok=True)
write('demo/river.wav', SR, np.rint(mix*(27400/np.max(np.abs(mix)))).astype('<i2'))
