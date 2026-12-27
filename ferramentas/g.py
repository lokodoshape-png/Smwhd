"""Gerador aberto de pixel art (All-In-One-Pixel-Model, licença OpenRAIL-M) + LCM (OpenRAIL++), rodando no processador."""
import torch,sys,json,time,os
from diffusers import StableDiffusionPipeline,LCMScheduler
torch.set_num_threads(2); os.chdir('/home/claude/gera')
p=StableDiffusionPipeline.from_pretrained('m',safety_checker=None,feature_extractor=None,requires_safety_checker=False,use_safetensors=False,torch_dtype=torch.float32,low_cpu_mem_usage=True)
p.scheduler=LCMScheduler.from_config(p.scheduler.config); p.load_lora_weights('lcm.safetensors'); p.fuse_lora(); p.set_progress_bar_config(disable=True)
os.makedirs('s',exist_ok=True)
for l in open(sys.argv[1]):
    if not l.strip(): continue
    d=json.loads(l); f=f"s/{d['n']}.png"
    if os.path.exists(f): continue
    t=time.time(); i=p(d['p'],negative_prompt=d.get('neg'),num_inference_steps=d.get('passos',7),guidance_scale=d.get('cfg',1.5),width=d.get('w',512),height=d.get('h',512),generator=torch.Generator().manual_seed(d.get('s',1))).images[0]; i.save(f); print(d['n'],round(time.time()-t),flush=True)
