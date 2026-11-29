# Usage (run inside a scratch copy of this folder that also holds fonts/, logo-512.png, a.jpg, b.jpg, c.jpg):
#   python3 film.py config.json stills        -> s*.jpg key frames to check
#   python3 film.py config.json full OUT.mp4  -> 15 s, 1080x1920, 30 fps, H.264, no audio
import sys, json, subprocess, pathlib
from playwright.sync_api import sync_playwright
cfg=json.load(open(sys.argv[1])); mode=sys.argv[2]; FPS=30; DUR=15.0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto(pathlib.Path('reel.html').resolve().as_uri()); pg.evaluate('c=>applyCfg(c)',cfg); pg.wait_for_timeout(1500)
    if mode=='stills':
        for t in (2.6,4.1,6.5,10.2,14.5):
            pg.evaluate(f'setT({t})'); pg.wait_for_timeout(150); pg.screenshot(path=f's{t}.jpg',type='jpeg',quality=80)
    else:
        out=pathlib.Path(sys.argv[3]); tmp=out.with_name('tmp_'+out.name)
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)):
            pg.evaluate(f'setT({i/FPS})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); rc=ff.wait()
        if rc==0: tmp.rename(out)
        print('rc',rc)
    b.close()
