"""Paisagens por lugar: parte da arte do mundo (prancha do Rafael) e pede o lugar da bíblia de mundos."""
import torch,sys,json,time,os,numpy as np,cv2
from PIL import Image
from diffusers import StableDiffusionImg2ImgPipeline,LCMScheduler
from diffusers import AutoencoderTiny
torch.set_num_threads(int(os.environ.get('NT','2'))); os.chdir('/home/claude/gera')
p=StableDiffusionImg2ImgPipeline.from_pretrained('m',safety_checker=None,feature_extractor=None,requires_safety_checker=False,use_safetensors=False,dtype=torch.float32,low_cpu_mem_usage=True)
p.scheduler=LCMScheduler.from_config(p.scheduler.config); p.load_lora_weights('lcm.safetensors'); p.fuse_lora(); p.vae=AutoencoderTiny.from_pretrained('ta'); p.set_progress_bar_config(disable=True); os.makedirs('s',exist_ok=True)
for l in open(sys.argv[1]):
    if not l.strip(): continue
    d=json.loads(l); f=f"s/{d['n']}.png"
    if os.path.exists(f): continue
    t=time.time(); im=Image.open(d['i']).convert('RGB').resize((d.get('w',768),d.get('h',384)),Image.NEAREST)
    r=p(d['p'],image=im,strength=d.get('f',.7),num_inference_steps=d.get('passos',9),guidance_scale=d.get('cfg',1.6),generator=torch.Generator().manual_seed(d.get('s',1))).images[0]; r.save(f); print(d['n'],round(time.time()-t),flush=True)
