import sys; sys.path[:0]=["audio_tools","examples/eight_oh_four"]
import numpy as np, adam, lively_man, song, soundfile as sf
from scipy.signal import resample_poly
SR=44100
up=lambda s: resample_poly(np.asarray(s,float),147,80)
def norm(s): return s/np.sqrt((s[np.abs(s)>.02]**2).mean())*.13
mum=lambda t: norm(up(np.concatenate([np.r_[lively_man.sentence(p,.8,"af_heart")[0],np.zeros(9600)] for p in t])))
A=lambda t: norm(up(adam.narrate(t)))
sil=lambda s: np.zeros(int(s*SR))
m=mum(["This song is for my son, Leo.","One year ago today, there was a red flash, and he disappeared."])
leo=mum(["Leo?"])
s=song.radio(song.band())
rest=song.band()
parts=[A("8:04. The song started. But this time, it stopped. And I heard a voice."),sil(.5),song.radio(m)*1.5,sil(.4),
 A("That's when I realised. The world never ended. Everyone was still there."),sil(.3),A("I was the one who disappeared."),sil(.7),
 A("I grabbed the microphone."),sil(.15),A("Mum?"),sil(.4),A("The radio went quiet. And then..."),sil(1.3),song.radio(leo)*1.6,sil(1)]
x=np.concatenate(parts); 
a=int(1.6*SR); b=int(3.4*SR); x[a:b]+=s[:b-a]*.45
i=len(parts[0])+len(parts[1])+len(parts[2])+len(parts[3])
j=i+sum(len(p) for p in parts[4:10])
bed=rest[int(15*SR):int(15*SR)+j-i].copy(); f=SR//2; bed[:f]*=np.linspace(0,1,f); bed[-f:]*=np.linspace(1,0,f)
x[i:j]+=bed*.3
sf.write("/tmp/end.wav",x,SR); print(len(x)/SR)
