"""Recut all animated shots to the Liam voiceover timing (shot boundaries are tied to word indices)."""
import json, subprocess
w = json.load(open('words_whisper.json')); t = lambda i: w[i][1]
END = w[-1][2] + 0.6
B = [('sh1a', 0, t(10) - 0.5), ('sh1b', t(10) - 0.5, t(14)), ('sh2', t(14), t(21)), ('sh3', t(21), t(30)),
     ('sh4', t(30), t(43)), ('sh5a', t(43), t(46)), ('sh5b', t(46), t(50)), ('sh5c', t(50), t(52)),
     ('sh6', t(52), t(60)), ('sh7', t(60), t(63)), ('sh7b', t(63), t(63) + 2.2), ('sh9', t(63) + 2.2, t(74)), ('sh10', t(74), END)]
# frame counts from cumulative boundaries so rounding never drifts (teaser = 39 frames)
fr = {}
for name, a, b in B:
    fr[name] = round(b * 30) - round(a * 30)
print({k: round(v / 30, 2) for k, v in fr.items()})
VF = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps=30"
CROP = "crop=iw/1.25:ih/1.25:iw-iw/1.25:ih-ih/1.25,"
PLAN = {'sh1a': ('closelaptop', 0.0, ''), 'sh1b': ('dozing', 4.6, ''), 'sh2': ('panic', 2.0, ''), 'sh3': ('twitch', 1.0, ''),
        'sh4': ('tower', 0.0, ''), 'sh5a': ('window', 2.0, CROP), 'sh5b': ('dinner', 0.8, ''), 'sh5c': ('buffering', 3.4, ''),
        'sh7': ('hopeful', 0.0, ''), 'sh9': ('floor', 1.5, ''), 'sh10': ('papersnow', 0.0, '')}
def nf(p):
    return int(subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip())
for shot, (clip, ss, pre) in PLAN.items():
    n = fr[shot]
    # if the clip is too short for this shot at this start point, start earlier
    ss = max(0.0, min(ss, 6.5 - n / 30))
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f'ai/{clip}.mp4','-vf',pre+VF,'-frames:v',str(n),
                    '-c:v','libx264','-crf','16','-preset','slow','-an',f'shots/{shot}.mp4'],check=True)
    m = nf(f'shots/{shot}.mp4'); print(shot, n, m, '' if m == n else 'SHORT')
# melt clip
M = '/tmp/claude-0/s/485894341781/scratchpad/melt1080.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-ss','0.3','-i',M,'-vf','fps=30','-frames:v',str(fr['sh7b']),'-c:v','libx264','-crf','16','-an','shots/sh7b.mp4'],check=True)
# sh6: poised hold, then the real slam landing on "send"
n6 = fr['sh6']; slam_at = round((t(59) - t(52)) * 30) - 4; hold = max(10, slam_at); rest = n6 - hold
subprocess.run(['python3','../../../studio/still2motion.py','stills/s6.png','/tmp/sh6hold.mp4','--dur',str(hold/30),'--move','push','--no-cutout'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','ai/send.mp4','-vf',VF,'-frames:v',str(rest),'-c:v','libx264','-crf','16','-an','/tmp/sh6slam.mp4'],check=True)
open('/tmp/sh6.txt','w').write("file '/tmp/sh6hold.mp4'\nfile '/tmp/sh6slam.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/sh6.txt','-c:v','libx264','-crf','16','-an','shots/sh6.mp4'],check=True)
print('sh6', n6, nf('shots/sh6.mp4'))
