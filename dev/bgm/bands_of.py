import sys,numpy as np,soundfile as sf
def bands(x,sr):
    F=np.abs(np.fft.rfft(x*np.hanning(len(x))));fr=np.fft.rfftfreq(len(x),1/sr)
    B=[20,60,120,250,500,1000,2000,4000,8000,12000];e=np.array([10*np.log10(np.sum(F[(fr>=B[i])&(fr<B[i+1])]**2)+1e-9) for i in range(len(B)-1)])
    return e-e.max()
