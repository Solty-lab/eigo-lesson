import subprocess,re,sys,json
def segs(path,thr,mind=0.25):
    out=subprocess.run(['ffmpeg','-hide_banner','-i',path,'-af',f'silencedetect=noise=-40dB:d={mind}','-f','null','-'],capture_output=True,text=True).stderr
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path],capture_output=True,text=True).stdout)
    ss=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',out)]
    se=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',out)]
    gaps=[(a,b) for a,b in zip(ss,se) if b-a>=thr]
    res=[];start=0.0
    for a,b in gaps:
        res.append([round(max(0,start-0.08),2),round(min(dur,a+0.12),2)]); start=b
    if dur-start>0.3: res.append([round(max(0,start-0.08),2),round(dur,2)])
    return res
d='/mnt/project-files/english-ipa/'
if __name__=="__main__":
  r={'normal':segs(d+'dialogue_normal.mp3',0.6),'slow':segs(d+'dialogue_slow.mp3',1.3),'words':segs(d+'words_48.mp3',1.0)}
  for k,v in r.items(): print(k,len(v),v[:3],v[-2:])
  json.dump(r,open('/home/user/tools/segs.json','w'))
