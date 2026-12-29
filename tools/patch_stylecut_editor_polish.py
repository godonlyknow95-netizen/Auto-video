from pathlib import Path
p=Path("www/index.html")
s=p.read_text(encoding="utf-8")

old="""const includeOriginal=$('includeOriginal').checked,audioBlob=await selectedAudio();
  if(audioBlob||includeOriginal){
   const AudioContextClass=window.AudioContext||window.webkitAudioContext;if(!AudioContextClass)throw Error('Thiết bị không hỗ trợ trộn âm thanh.');
   audioCtx=new AudioContextClass();await audioCtx.resume();const destination=audioCtx.createMediaStreamDestination();
   if(audioBlob){audioURL=URL.createObjectURL(audioBlob);audioEl=new Audio();audioEl.src=audioURL;audioEl.loop=true;audioEl.preload='auto';const source=audioCtx.createMediaElementSource(audioEl),gain=audioCtx.createGain();const musicLevel=Math.max(0,Math.min(1.5,(Number($('audioVolume').value)||0)/100)),offset=Math.max(0,Number($('musicOffset').value)||0),fadeIn=Math.max(0,Number($('musicFadeIn').value)||0),fadeOut=Math.max(0,Number($('musicFadeOut').value)||0);gain.gain.value=0;source.connect(gain).connect(destination);audioEl._gain=gain;audioEl.dataset.offset=String(offset);audioEl.dataset.level=String(musicLevel);audioEl.dataset.fadein=String(fadeIn);audioEl.dataset.fadeout=String(fadeOut);}
"""
new="""const includeOriginal=$('includeOriginal').checked,audioBlob=await selectedAudio();let musicSource=null,musicGain=null;
  if(audioBlob||includeOriginal){
   const AudioContextClass=window.AudioContext||window.webkitAudioContext;if(!AudioContextClass)throw Error('Thiết bị không hỗ trợ trộn âm thanh.');
   audioCtx=new AudioContextClass();await audioCtx.resume();const destination=audioCtx.createMediaStreamDestination();
   if(audioBlob){const encoded=await audioBlob.arrayBuffer();const decoded=await audioCtx.decodeAudioData(encoded.slice(0));musicSource=audioCtx.createBufferSource();musicSource.buffer=decoded;musicSource.loop=true;musicGain=audioCtx.createGain();const level=Math.max(0,Math.min(1.5,(Number($('audioVolume').value)||0)/100)),offset=Math.max(0,Number($('musicOffset').value)||0),fadeIn=Math.max(0,Number($('musicFadeIn').value)||0),fadeOut=Math.max(0,Number($('musicFadeOut').value)||0);musicGain.gain.setValueAtTime(0,audioCtx.currentTime);musicSource.connect(musicGain).connect(destination);musicSource._level=level;musicSource._offset=offset;musicSource._fadeIn=fadeIn;musicSource._fadeOut=fadeOut;}
"""
if "musicSource=audioCtx.createBufferSource()" not in s:
 if s.count(old)!=1: raise SystemExit("Music setup match count: "+str(s.count(old)))
 s=s.replace(old,new,1)

old="""rec.start(300);if(audioEl){try{await audioEl.play()}catch(e){throw Error('Không phát được nhạc nền đã chọn: '+e.message)}}
  const title=$('videoTitle').value.trim(),frameDelay=1000/24;let elapsedTotal=0;
"""
new="""rec.start(300);if(musicSource&&musicGain){const startAt=audioCtx.currentTime+0.06,level=musicSource._level,offset=Math.min(total,musicSource._offset),fadeIn=musicSource._fadeIn,fadeOut=musicSource._fadeOut,fadeInEnd=Math.min(total,offset+fadeIn);musicGain.gain.setValueAtTime(0,startAt);musicGain.gain.setValueAtTime(0,startAt+offset);if(fadeIn>0&&fadeInEnd>offset)musicGain.gain.linearRampToValueAtTime(level,startAt+fadeInEnd);else musicGain.gain.setValueAtTime(level,startAt+offset);if(fadeOut>0&&total>fadeInEnd){const fadeOutStart=Math.max(fadeInEnd,total-fadeOut);if(fadeOutStart>fadeInEnd)musicGain.gain.setValueAtTime(level,startAt+fadeOutStart);musicGain.gain.linearRampToValueAtTime(0,startAt+total);}musicSource.start(startAt);}
  const title=$('videoTitle').value.trim(),frameDelay=1000/24;let elapsedTotal=0;
"""
if "musicSource.start(startAt)" not in s:
 if s.count(old)!=1: raise SystemExit("Music start match count: "+str(s.count(old)))
 s=s.replace(old,new,1)

frame="""    if(audioEl&&audioCtx){const t=audioCtx.currentTime,elapsed=elapsedTotal+Math.min(asset.duration,local),offset=Number(audioEl.dataset.offset)||0,level=Number(audioEl.dataset.level)||0,fi=Number(audioEl.dataset.fadein)||0,fo=Number(audioEl.dataset.fadeout)||0,musicElapsed=elapsed-offset,fade=musicElapsed<0?0:Math.min(fi>0?Math.min(1,musicElapsed/fi):1,fo>0?Math.min(1,Math.max(0,(total-elapsed)/fo)):1);audioEl._gain?.gain?.setTargetAtTime(level*fade,t,.035)}
"""
s=s.replace(frame,"")
s=s.replace("if(audioEl)audioEl.pause();if(audioURL)URL.revokeObjectURL(audioURL);if(audioCtx){try{await audioCtx.close()}catch(e){}}",
"if(musicSource){try{musicSource.stop()}catch(e){}}if(audioURL)URL.revokeObjectURL(audioURL);if(audioCtx){try{await audioCtx.close()}catch(e){}}")

s=s.replace(".file-row,.style-row,.audio-row{border:1px solid var(--ln);border-radius:11px;padding:11px;margin-top:8px;background:var(--soft)}",
".file-row,.style-row,.audio-row{border:1px solid var(--ln);border-radius:9px;padding:6px 8px;margin-top:5px;background:var(--soft)}")
s=s.replace(".order-controls{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.order-controls button{min-width:44px}",
".order-controls{display:flex;gap:4px;flex-wrap:wrap;margin-top:4px}.order-controls button{min-width:36px;min-height:32px;padding:4px 7px;font-size:12px}")
s=s.replace(".file-controls{display:grid;grid-template-columns:1fr 1fr;gap:8px;align-items:end;margin-top:8px}.file-controls button{min-height:40px}",
".file-controls{display:grid;grid-template-columns:1fr 1fr;gap:6px;align-items:end;margin-top:4px}.file-controls button{min-height:32px}.file-controls label{font-size:12px;margin:4px 0 2px}.file-controls input{min-height:34px;padding:5px 8px;font-size:14px}")
s=s.replace("<title>StyleCut 1.2</title>","<title>StyleCut 1.4</title>")
s=s.replace("StyleCut 1.2 · Xử lý cục bộ","StyleCut 1.4 · Xử lý cục bộ")
s=s.replace("THƯ VIỆN PHONG CÁCH DỰNG VIDEO · 1.1","THƯ VIỆN PHONG CÁCH DỰNG VIDEO · 1.4")

if "musicSource.start(startAt)" not in s: raise SystemExit("Music patch verification failed")
p.write_text(s,encoding="utf-8")
print("Patched smooth Web Audio music and compact media cards.")
