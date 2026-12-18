from show import *
def movie():
    w,h=1920,816
    draw=open_city(w,h)
    fps=24
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',str(w)+'x'+str(h),'-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','fast','-threads','2','-maxrate','19M','-bufsize','23M','-movflags','+faststart','demo/silent.mp4']
    writer=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    start=time.monotonic()
    for i,shot in enumerate(TAKES):
        for j in range(fps*3):
            cam=frame_cam(shot,j/(fps*3),j/fps)
            rgb=draw(cam,frame_cam(shot,(j+.72)/(fps*3),j/fps))
            writer.stdin.write(rgb)
            if j%36==0:print(shot[0],j,round(time.monotonic()-start,1),flush=True)
    writer.stdin.close()
    if writer.wait():raise RuntimeError('Encoder failed')
if __name__=='__main__':movie()
