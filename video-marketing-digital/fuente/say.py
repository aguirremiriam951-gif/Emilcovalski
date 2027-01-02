import sherpa_onnx as s,soundfile as sf,numpy as np,sys,json,os
L=["¡Pará!","Detrás de cada anuncio que viste, hay alguien que cobró por hacerlo.","Alguien lo escribió.","Alguien lo diseñó.","Alguien lo editó.","Alguien lo publicó.","Eso es marketing digital.","Y ese alguien, podés ser vos.","Desde tu casa. Con tu celular. Con clientes de cualquier parte del mundo.","Primero, aprendés una habilidad.","Después, ayudás a un negocio a vender.","Y así, empezás a vivir de internet.","No es magia, ni plata fácil. Es un oficio. Y se aprende.","Dejá de mirar la pantalla. Empezá a vivir de ella.","Escribime la palabra: quiero. Y te cuento cómo empezar."]
m='model/'
c=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(m+'duration_predictor.onnx',m+'text_encoder.onnx',m+'vector_estimator.onnx',m+'vocoder.onnx',m+'tts.json',m+'unicode_indexer.bin',m+'voice.bin'),num_threads=1))
t=s.OfflineTts(c);print('spk',t.num_speakers,t.sample_rate)
def f0(x,sr):
    r=[]
    for i in range(0,len(x)-2048,2048):
        w=x[i:i+2048]
        if np.sqrt((w**2).mean())<.03:continue
        a=np.correlate(w,w,'full')[2047:];lo,hi=sr//400,sr//75
        k=lo+a[lo:hi].argmax()
        if a[k]>.4*a[0]:r.append(sr/k)
    return (np.median(r),np.std(r)) if r else (0,0)
def gen(txt,sid,sp,steps=16):
    g=s.GenerationConfig();g.sid=sid;g.speed=sp;g.num_steps=steps;g.extra={"lang":"es"}
    a=t.generate(txt,g);x=np.array(a.samples,dtype=np.float32)
    k=np.where(abs(x)>.012)[0];return x[max(0,k[0]-400):k[-1]+2500]
if __name__=='__main__':
    os.makedirs('o',exist_ok=True)
    for sid in ([int(a) for a in sys.argv[1:]] or range(t.num_speakers)):
        d=[];al=[]
        for i,l in enumerate(L):
            if len(sys.argv)==1 and i not in(0,1,7):continue
            x=gen(l,sid,1.08);sf.write(f'o/s{sid}_{i:02d}.wav',x,t.sample_rate);d.append(round(len(x)/t.sample_rate,2));al.append(x)
        print(sid,d,f0(np.concatenate(al),t.sample_rate))
