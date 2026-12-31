import cv2,sys,shutil,os
for n in sys.argv[1:]:
    s=f'/mnt/user-data/uploads/Games/Riky World/sprites/{n}.jpeg'; shutil.copy(s,'/home/claude/rw/tools/hf13/'); I=cv2.imread(s); print(n,I.shape); cv2.imwrite(f'/tmp/{n}.jpg',cv2.resize(I,(1080,720),interpolation=cv2.INTER_AREA))
