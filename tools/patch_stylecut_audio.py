from pathlib import Path

p = Path("www/index.html")
s = p.read_text(encoding="utf-8")
old = """  await v.play();
  await new Promise((resolve,reject)=>{let done=false;const finish=err=>{if(done)return;done=true;clearTimeout(timer);v.removeEventListener('ended',onEnd);err?reject(err):resolve()};const onEnd=()=>finish();const timer=setTimeout(()=>finish(Error('Quá thời gian chờ video kết thúc.')),Math.min(2*60*60*1000,Math.ceil(v.duration*1000)+5000));v.addEventListener('ended',onEnd,{once:true});});"""
new = """  // Android WebView can miss the ended event; also monitor playback position.
  let cancelWait=()=>{};
  const waitForEnd=new Promise((resolve,reject)=>{
   let settled=false,lastTime=v.currentTime,lastAdvance=Date.now();
   const duration=Number.isFinite(v.duration)&&v.duration>0?v.duration:0;
   const limit=Math.min(2*60*60*1000,Math.max(60000,(duration||3600)*1500+30000));
   const finish=err=>{
    if(settled)return;settled=true;clearInterval(poll);clearTimeout(deadline);
    v.removeEventListener('ended',onEnd);v.removeEventListener('error',onError);
    err?reject(err):resolve();
   };
   cancelWait=finish;
   const onEnd=()=>finish();
   const onError=()=>finish(Error('Video mẫu gặp lỗi trong lúc phát.'));
   const poll=setInterval(()=>{
    const now=Date.now(),time=v.currentTime||0,actualDuration=Number.isFinite(v.duration)&&v.duration>0?v.duration:duration;
    if(time>lastTime+0.03){lastTime=time;lastAdvance=now;}
    const tolerance=Math.max(0.45,actualDuration*0.003);
    if(v.ended||(actualDuration>0&&time>=actualDuration-tolerance)||(v.paused&&actualDuration>0&&time>=actualDuration-tolerance)){finish();return}
    if(now-lastAdvance>25000&&time<0.1)finish(Error('Video không bắt đầu phát hoặc bị dừng giữa chừng.'));
   },250);
   const deadline=setTimeout(()=>finish(Error('Video bị đứng hoặc không phát hết trong thời gian cho phép.')),limit);
   v.addEventListener('ended',onEnd,{once:true});v.addEventListener('error',onError,{once:true});
  });
  try{await v.play()}catch(playError){cancelWait(Error('Không phát được video mẫu: '+playError.message));await waitForEnd.catch(()=>{});throw Error('Không phát được video mẫu: '+playError.message)}
  await waitForEnd;"""
if s.count(old) != 1:
    raise SystemExit(f"Expected one old wait block, found {s.count(old)}")
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("Patched StyleCut audio extraction wait logic.")
