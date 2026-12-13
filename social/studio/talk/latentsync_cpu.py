#!/usr/bin/env python3
"""latentsync_cpu: run ByteDance LatentSync 1.5 (open diffusion lip-sync model) locally on CPU. It redraws the mouth
region of an existing talking video (ours, from lips.py) so lips and teeth match the audio, frame by frame, the way
GPU tools do. Nothing is uploaded anywhere.

  ~/.venvs/jv/bin/python social/studio/talk/latentsync_cpu.py --video in.mp4 --audio vo.wav --out out.mp4 [--steps 20]

Setup: bash social/studio/talk/setup_latentsync.sh
CPU tricks: bf16 autocast (AMX), DeepCache (reuses deep UNet features every 3 steps).
"""
import argparse, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('LATENTSYNC', os.path.expanduser('~/.cache/latentsync/LatentSync'))
sys.path.insert(0, os.path.join(HERE, 'latentsync_shim'))
sys.path.insert(1, REPO)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True); ap.add_argument('--audio', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--steps', type=int, default=20); ap.add_argument('--guidance', type=float, default=1.5)
    ap.add_argument('--seed', type=int, default=1247); ap.add_argument('--deepcache', type=int, default=1)
    ap.add_argument('--chunk_frames', type=int, default=48)
    ap.add_argument('--config', default='configs/unet/stage2.yaml')          # 1.6: configs/unet/stage2_512.yaml
    ap.add_argument('--ckpt', default='checkpoints/latentsync_unet.pt')      # 1.6: ~/.cache/latentsync/ckpt16/latentsync_unet.pt
    ap.add_argument('--shift', type=int, default=2)   # LatentSync draws the mouth ~3 frames late (SyncNet): pull video earlier
    a = ap.parse_args()
    a.ckpt = os.path.expanduser(a.ckpt)
    video, audio, out = (os.path.abspath(p) for p in (a.video, a.audio, a.out))
    os.chdir(REPO)                                   # the repo uses relative paths (configs/, checkpoints/)
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    from omegaconf import OmegaConf
    from diffusers import AutoencoderKL, DDIMScheduler
    from latentsync.models.unet import UNet3DConditionModel
    from latentsync.pipelines.lipsync_pipeline import LipsyncPipeline
    from latentsync.whisper.audio2feature import Audio2Feature
    from accelerate.utils import set_seed
    t0 = time.time()
    config = OmegaConf.load(a.config)
    scheduler = DDIMScheduler.from_pretrained('configs')
    audio_encoder = Audio2Feature(model_path='checkpoints/whisper/tiny.pt', device='cpu',
                                  num_frames=config.data.num_frames, audio_feat_length=config.data.audio_feat_length)
    vae = AutoencoderKL.from_pretrained(os.path.expanduser('~/.cache/latentsync/sd-vae-ft-mse'),
                                        torch_dtype=torch.float32)
    vae.enable_slicing(); vae.enable_tiling()          # decode frame-by-frame, in tiles: bounded RAM at 512 px
    vae.config.scaling_factor = 0.18215
    vae.config.shift_factor = 0
    unet, _ = UNet3DConditionModel.from_pretrained(OmegaConf.to_container(config.model),
                                                   a.ckpt, device='cpu')
    pipe = LipsyncPipeline(vae=vae, audio_encoder=audio_encoder, unet=unet, scheduler=scheduler).to('cpu')
    if a.deepcache:
        from DeepCache import DeepCacheSDHelper
        h = DeepCacheSDHelper(pipe=pipe)
        h.set_params(cache_interval=3, cache_branch_id=0)
        h.enable()
    # whisper must run in fp32 (its numpy export rejects bf16): switch autocast off just for the audio encoder
    for name in ('audio2feat', '_audio2feat'):
        if hasattr(Audio2Feature, name):
            fn = getattr(Audio2Feature, name)
            def wrap(self, *ar, _fn=fn, **kw):
                with torch.autocast('cpu', enabled=False):
                    return _fn(self, *ar, **kw)
            setattr(Audio2Feature, name, wrap)
    # bf16 weights stored once (AMX matmuls, half the RAM); inputs cast at the UNet door, outputs back to fp32
    pipe.unet.to(torch.bfloat16)
    _fwd = pipe.unet.forward
    def unet_bf16(sample, timestep, encoder_hidden_states=None, *ar, **kw):
        o = _fwd(sample.to(torch.bfloat16), timestep,
                 None if encoder_hidden_states is None else encoder_hidden_states.to(torch.bfloat16), *ar, **kw)
        if hasattr(o, 'sample'):
            o.sample = o.sample.float()
        elif isinstance(o, tuple):
            o = tuple(x.float() if torch.is_tensor(x) else x for x in o)
        return o
    pipe.unet.forward = unet_bf16
    set_seed(a.seed)
    print(f'loaded in {time.time() - t0:.0f}s', flush=True)
    import subprocess, tempfile
    t1 = time.time()
    tmp = tempfile.mkdtemp(prefix='ls_')
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio],
                               capture_output=True, text=True).stdout.strip())
    step = a.chunk_frames / 25.0                      # 48 frames = 3 LatentSync windows of 16, bounded RAM
    parts, k = [], 0
    while k * step < dur - 0.05:
        s0 = k * step; ln = min(step, dur - s0)
        v = os.path.join(tmp, f'v{k}.mp4'); w = os.path.join(tmp, f'a{k}.wav'); o = os.path.join(tmp, f'o{k}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-i', video, '-t', f'{ln:.3f}', '-an',
                        '-r', '25', '-c:v', 'libx264', '-crf', '12', v], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s0:.3f}', '-i', audio, '-t', f'{ln:.3f}', '-ar', '16000',
                        '-ac', '1', w], check=True)
        pipe(video_path=v, audio_path=w, video_out_path=o, num_frames=config.data.num_frames,
             num_inference_steps=a.steps, guidance_scale=a.guidance, weight_dtype=torch.float32,
             width=config.data.resolution, height=config.data.resolution,
             mask_image_path=config.data.mask_image_path, temp_dir=os.path.join(tmp, f't{k}'))
        parts.append(o); k += 1
        import gc; gc.collect()
        print(f'chunk {k} done ({time.time() - t1:.0f}s)', flush=True)
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    vf = ['-vf', f'trim=start_frame={a.shift},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop={a.shift}'] if a.shift else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', audio, *vf, '-map', '0:v',
                    '-map', '1:a', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
                    out], check=True)
    print(f'latentsync done in {time.time() - t1:.0f}s -> {out}', flush=True)

if __name__ == '__main__':
    main()
