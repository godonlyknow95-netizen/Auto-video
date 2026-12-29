from pathlib import Path

p = Path("www/index.html")
s = p.read_text(encoding="utf-8")

helper = r"""
async function saveStyleCutBlob(blob,fileName){
 const plugin=window.Capacitor?.Plugins?.FileSaver;
 if(plugin?.beginSave&&plugin?.appendSaveChunk&&plugin?.finishSave){
  const chunkSize=192*1024;
  await plugin.beginSave({fileName,mimeType:blob.type||'application/octet-stream'});
  try{
   for(let offset=0,index=0;offset<blob.size;offset+=chunkSize,index++){
    const part=blob.slice(offset,Math.min(blob.size,offset+chunkSize));
    const dataUrl=await new Promise((resolve,reject)=>{
     const reader=new FileReader();
     reader.onload=()=>resolve(String(reader.result).split(',')[1]||'');
     reader.onerror=()=>reject(Error('Không đọc được phần video để lưu.'));
     reader.readAsDataURL(part);
    });
    if(!dataUrl)throw Error('Dữ liệu video rỗng tại phần '+(index+1)+'.');
    await plugin.appendSaveChunk({index,data:dataUrl});
   }
   const result=await plugin.finishSave();
   if(!result?.saved)throw Error('Android chưa xác nhận lưu video.');
   return true;
  }catch(error){
   try{await plugin.abortSave()}catch(ignore){}
   throw error;
  }
 }
 const url=URL.createObjectURL(blob),a=document.createElement('a');
 a.href=url;a.download=fileName;document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),60000);
 return false;
}
"""
if "async function saveStyleCutBlob(" not in s:
    marker = "async function build(download)"
    if s.count(marker) != 1:
        raise SystemExit("Cannot locate build(download) function.")
    s = s.replace(marker, helper + "\n" + marker, 1)

start_token = "if(download){const a=document.createElement('a');a.href=outputURL;"
start = s.find(start_token)
if start >= 0:
    status_start = s.find("msg('exportStatus',", start)
    end_token = "}" + chr(96) + ")"
    end = s.find(end_token, status_start)
    if status_start < 0 or end < 0:
        raise SystemExit("Cannot find export status boundary.")
    end += len(end_token)
    replacement = """let saved=false;if(download){const ext=blob.type.includes('mp4')?'mp4':'webm';const stamp=new Date().toISOString().replace(/[:.]/g,'-');saved=await saveStyleCutBlob(blob,'StyleCut-'+stamp+'.'+ext)}msg('exportStatus','Đã dựng xong · '+(blob.size/1048576).toFixed(2)+' MB · '+(blob.type.includes('mp4')?'MP4':'WebM')+(download?(saved?' · Đã lưu vào Downloads':' · Đã gửi yêu cầu tải xuống trình duyệt'):''))"""
    s = s[:start] + replacement + s[end:]
elif "saveStyleCutBlob(blob," not in s:
    raise SystemExit("Cannot find existing export download block.")

p.write_text(s, encoding="utf-8")
print("Patched export to send video in small chunks.")
