"""Replace still-motion shots with real AI animation (minimax-h3 768p), trimmed to each shot's exact frame count."""
import subprocess, json
def nf(p):
    return int(subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip())
VF = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps=30"
CROP = "crop=iw/1.25:ih/1.25:iw-iw/1.25:ih-ih/1.25,"
# shot: (clip, start sec, extra filter)
PLAN = {'teaser': ('tower', 4.0, ''), 'sh1a': ('closelaptop', 0.0, ''), 'sh1b': ('dozing', 4.6, ''),
        'sh2': ('panic', 2.5, ''), 'sh3': ('twitch', 1.0, ''), 'sh4': ('tower', 0.0, ''),
        'sh5a': ('window', 2.0, CROP), 'sh5b': ('dinner', 0.8, ''), 'sh5c': ('buffering', 3.4, ''),
        'sh7': ('hopeful', 0.0, ''), 'sh9': ('floor', 1.5, ''), 'sh10': ('papersnow', 0.58, '')}
for shot, (clip, ss, pre) in PLAN.items():
    n = nf(f'shots_still/{shot}.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f'ai/{clip}.mp4','-vf',pre+VF,'-frames:v',str(n),
                    '-c:v','libx264','-crf','16','-preset','slow','-an',f'shots/{shot}.mp4'],check=True)
    m = nf(f'shots/{shot}.mp4')
    print(shot, n, m, 'OK' if m == n else 'SHORT')
# sh6: hold the poised first frame (still motion) then the real slam on "send"
n6 = nf('shots_still/sh6.mp4'); hold = n6 - 30
subprocess.run(['python3','../../../studio/still2motion.py','stills/s6.png','/tmp/sh6hold.mp4','--dur',str(hold/30),'--move','push','--no-cutout'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','ai/send.mp4','-vf',VF,'-frames:v','30','-c:v','libx264','-crf','16','-an','/tmp/sh6slam.mp4'],check=True)
open('/tmp/sh6.txt','w').write("file '/tmp/sh6hold.mp4'\nfile '/tmp/sh6slam.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/sh6.txt','-c:v','libx264','-crf','16','-an','shots/sh6.mp4'],check=True)
print('sh6', n6, nf('shots/sh6.mp4'))
