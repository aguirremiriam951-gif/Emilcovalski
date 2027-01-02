# disco-house 120bpm, 19 compases. Todo con instrumentos muestreados (FluidR3)
import mido,random
random.seed(4);T=480;M=mido.MidiFile(ticks_per_beat=T);ev={}
def n(ch,p,b,d,v):
    j=random.randint(-5,5)
    ev.setdefault(ch,[]).append((max(0,int(b*T)+j),1,p,max(1,min(127,v+random.randint(-6,6)))));ev[ch].append((int((b+d)*T),0,p,0))
n(6,60,0,1.9,110);n(9,36,2,.5,118);n(9,49,2,2,70)
prog={6:119,0:0,1:33,2:28,3:48,4:61,5:49}
ch=[("Fm",41,[56,60,63,67]),("Bb",46,[56,58,62,65]),("Eb",39,[55,58,62,65]),("C",36,[55,58,60,64])]
def chord(bar):return ch[bar%4]
for bar in range(19):
    b=bar*4;_,r,c=chord(bar-3 if bar>=3 else bar)
    full=3<=bar<=11 or 14<=bar<=17; brk=bar in(12,13)
    if bar in(1,2):
        for p in c:n(0,p,b,3.8,62)
        n(1,r,b,3.5,70)
        for p in c[1:]:n(3,p,b,4,44+bar*8)
    if bar==2:
        for i in range(8):n(9,38,b+2+i/4,.2,45+i*8)
    if full:
        for q in range(4):
            n(9,36,b+q,.3,112)
            n(9,42,b+q,.1,55);n(9,46,b+q+.5,.3,76);n(9,42,b+q+.25,.1,38);n(9,42,b+q+.75,.1,44)
        for q in(1,3):n(9,38,b+q,.3,92);n(9,39,b+q,.3,88)
        for s,p,d in((0,0,.4),(.75,12,.2),(1.5,0,.3),(2,12,.3),(2.5,10,.2),(3,0,.3),(3.5,7,.3)):n(1,r+p,b+s,d,98)
        for s in(.5,1.25,1.75,2.5,3.25,3.75):
            for p in c:n(2,p+12,b+s,.12,68)
        for s in(0,1.5,3):
            for p in c:n(0,p,b+s,.35,78)
        if bar>=5:
            for p in c[1:]:n(3,p+12,b,3.9,70)
        if bar>=9 or bar%4==2:
            for s,p in((0,c[3]+12),(1.5,c[2]+12),(2,c[3]+12),(3,c[1]+24)):n(5,p,b+s,.9 if s!=1.5 else .4,72)
    if brk:
        for p in c:n(0,p,b,3.8,66)
        n(1,r,b,3.6,74)
        for p in c[1:]:n(3,p,b,4,54+(bar-12)*12)
        if bar==13:
            for i in range(8):n(9,38,b+2+i/4,.2,50+i*8)
    if bar in(3,7,9,14,16):n(9,49,b,2,92)
    if bar==18:
        for p in[53,56,60,63,67]:n(0,p,b,3.5,90);n(3,p+12,b,3,70)
        n(1,41,b,3,100);n(9,36,b,.5,115);n(9,49,b,3,98)
t0=mido.MidiTrack([mido.MetaMessage('set_tempo',tempo=500000)]);M.tracks.append(t0)
vol={6:100,0:84,1:104,2:70,3:72,4:60,5:66,9:112};pan={6:64,0:58,1:64,2:92,3:40,5:74,9:64}
for c,e in ev.items():
    t=mido.MidiTrack();M.tracks.append(t);c9=c
    if c!=9:t.append(mido.Message('program_change',channel=c,program=prog[c]))
    t.append(mido.Message('control_change',channel=c,control=7,value=vol[c]));t.append(mido.Message('control_change',channel=c,control=10,value=pan[c]))
    k=0
    for tm,on,p,v in sorted(e):
        t.append(mido.Message('note_on',channel=c,note=p,velocity=v if on else 0,time=tm-k));k=tm
M.save('m.mid')
