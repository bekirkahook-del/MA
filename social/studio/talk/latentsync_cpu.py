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
    a = ap.parse_args()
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
    config = OmegaConf.load('configs/unet/stage2.yaml')
    scheduler = DDIMScheduler.from_pretrained('configs')
    audio_encoder = Audio2Feature(model_path='checkpoints/whisper/tiny.pt', device='cpu',
                                  num_frames=config.data.num_frames, audio_feat_length=config.data.audio_feat_length)
    vae = AutoencoderKL.from_pretrained(os.path.expanduser('~/.cache/latentsync/sd-vae-ft-mse'),
                                        torch_dtype=torch.float32)
    vae.config.scaling_factor = 0.18215
    vae.config.shift_factor = 0
    unet, _ = UNet3DConditionModel.from_pretrained(OmegaConf.to_container(config.model),
                                                   'checkpoints/latentsync_unet.pt', device='cpu')
    pipe = LipsyncPipeline(vae=vae, audio_encoder=audio_encoder, unet=unet, scheduler=scheduler).to('cpu')
    if a.deepcache:
        from DeepCache import DeepCacheSDHelper
        h = DeepCacheSDHelper(pipe=pipe)
        h.set_params(cache_interval=3, cache_branch_id=0)
        h.enable()
    set_seed(a.seed)
    print(f'loaded in {time.time() - t0:.0f}s', flush=True)
    t1 = time.time()
    with torch.autocast('cpu', dtype=torch.bfloat16):
        pipe(video_path=video, audio_path=audio, video_out_path=out, num_frames=config.data.num_frames,
             num_inference_steps=a.steps, guidance_scale=a.guidance, weight_dtype=torch.float32,
             width=config.data.resolution, height=config.data.resolution,
             mask_image_path=config.data.mask_image_path,
             temp_dir=os.path.join(os.path.dirname(out), 'ls_tmp'))
    print(f'latentsync done in {time.time() - t1:.0f}s -> {out}', flush=True)


if __name__ == '__main__':
    main()
