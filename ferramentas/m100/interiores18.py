from PIL import Image,ImageOps,ImageEnhance,ImageFilter
S='/home/claude/rw/tools/hf13/s18_i%d.jpeg'; F='/home/claude/rw/jogo/fundos/i_%d.fundo'; W=Image.new('RGB',(1560,792))
for n,k in enumerate([1,2,3,4,7,8]):
    im=Image.open(S%k).convert('RGB'); w,h=im.size; nh=w//2; im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh)).resize((540,270),Image.LANCZOS) # pixel de 2, como as outras paisagens
    im=im.quantize(160,method=Image.MEDIANCUT,dither=0).convert('RGB').resize((1080,540),0); im=ImageEnhance.Brightness(im).enhance(1.16); im=ImageEnhance.Contrast(im).enhance(.94)
    o=Image.new('RGB',(2160,540)); o.paste(im,(0,0)); o.paste(ImageOps.mirror(im),(1080,0)); o.save(F%k,'WEBP',quality=84,method=6); import os; print(k,os.path.getsize(F%k)//1024,'KB'); W.paste(im.resize((780,390)).resize((520,260)),(n%3*520,n//3*264))
W.crop((0,0,1560,528)).save('/tmp/int.jpg')
