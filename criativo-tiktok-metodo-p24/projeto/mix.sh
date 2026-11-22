ffmpeg -v error -y -i voice_raw.wav -i music.wav -i sfx.wav -filter_complex "
[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=75,equalizer=f=220:t=q:w=1:g=-2.5,equalizer=f=3000:t=q:w=1.2:g=3,equalizer=f=10000:t=q:w=1:g=2.5,deesser=i=0.4,acompressor=threshold=-22dB:ratio=3.2:attack=4:release=90:makeup=4,aecho=0.9:0.6:28|47:0.06|0.04,alimiter=limit=0.92,asplit=2[v][key];
[1:a]volume=0.30[m];
[m][key]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350:makeup=1[md];
[2:a]volume=0.5[s];
[v][md][s]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.2:LRA=11[out]" -map "[out]" -ar 48000 mix.wav
