"""FastWan 2.2 TI2V 5B on a plain CPU: one still + words in, a moving clip out. Apache 2.0, 0 credits.

Three stages, one big net in memory at a time (15 GB box): words (11 GB) -> motion (10 GB) -> pixels (3 GB).
"""
import gc, hashlib, os, time

import numpy as np
import torch

from . import color, fastconv, pixels, sampler

HOME = os.path.expanduser(os.environ.get('WAN5_DIR', '~/.cache/wan5'))
FPS = 24


def log(msg):
    print(msg, flush=True)


def words(prompt):
    """Text -> embeddings, cached on disk by prompt, so a second seed never reloads the 11 GB text net."""
    path = os.path.join(HOME, 'emb', hashlib.sha1(prompt.encode()).hexdigest() + '.pt')
    if os.path.exists(path):
        try:
            return torch.load(path)
        except Exception:
            os.remove(path)                        # half-written by a killed run
    from transformers import AutoTokenizer, UMT5EncoderModel
    tok = AutoTokenizer.from_pretrained(os.path.join(HOME, 'tokenizer'))
    net = UMT5EncoderModel.from_pretrained(os.path.join(HOME, 'text_encoder'), dtype=torch.bfloat16).eval()
    t = tok([prompt], padding='max_length', max_length=512, truncation=True, return_tensors='pt')
    n = int(t.attention_mask.sum())
    with torch.no_grad():
        e = net(t.input_ids[:, :n], attention_mask=t.attention_mask[:, :n])[0]
    out = torch.zeros(1, 512, e.shape[-1], dtype=torch.bfloat16)
    out[:, :n] = e
    del net
    gc.collect()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save(out, path + '.tmp')
    os.replace(path + '.tmp', path)
    return out


def load_vae(dtype=torch.bfloat16):
    from diffusers import AutoencoderKLWan
    vae = AutoencoderKLWan.from_pretrained(os.path.join(HOME, 'vae'), torch_dtype=dtype).eval()
    fastconv.speed_up(vae)
    return vae


def stats(vae):
    m = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1)
    s = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1)
    return m, s


def cover(path, width, height):
    """Open a still and crop it to fill the frame (never stretch)."""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    k = max(width / im.width, height / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - width) // 2, (im.height - height) // 2
    return im.crop((x, y, x + width, y + height))


def encode(vae, image):
    px = torch.from_numpy(np.asarray(image).copy()).permute(2, 0, 1)[None, :, None].float() / 127.5 - 1
    m, s = stats(vae)
    with torch.no_grad():
        return (vae.encode(px.to(vae.dtype)).latent_dist.mode().float() - m) / s


def decode(vae, lat):
    """Latent clip -> frames, yielded as they are made, so a long clip never sits in memory."""
    m, s = stats(vae)
    for f in pixels.Decoder(vae)(lat * s + m):
        yield ((f + 1) * 127.5).round().byte().permute(1, 2, 0).numpy()


def write(path, frames):
    """Near-lossless mp4, under a temporary name until it is whole: a killed run never leaves half a take behind."""
    import imageio.v2 as imageio
    tmp = os.path.splitext(path)[0] + '.part.mp4'
    with imageio.get_writer(tmp, fps=FPS, codec='libx264', macro_block_size=1,
                            output_params=['-crf', '10', '-pix_fmt', 'yuv420p']) as w:
        for f in frames:
            w.append_data(f)
    os.replace(tmp, path)


def ready():
    """Are the weights on this box?"""
    need = ('tokenizer', 'text_encoder/config.json', 'vae/diffusion_pytorch_model.safetensors',
            'transformer/diffusion_pytorch_model.safetensors')
    return all(os.path.exists(os.path.join(HOME, n)) for n in need)


def load_motion():
    from diffusers import WanTransformer3DModel
    return WanTransformer3DModel.from_pretrained(os.path.join(HOME, 'transformer'), torch_dtype=torch.bfloat16).eval()


def generate(still, prompt, out, width=544, height=960, frames=73, seeds=(7,), keep_latents=False, hold_color=True,
             echo=0, settle=0):
    """One still, one prompt, any number of seeds (the big nets load once). Returns the clips written.
    `settle`: that many opening frames are left out of the clip (light and colour are still matched to the picture)."""
    shape = sampler.grid(width, height, frames)
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    emb = words(prompt); log(f'words {time.time() - t0:.0f}s')
    t = time.time()
    picture = cover(still, width, height)
    vae = load_vae(); first = encode(vae, picture); del vae; gc.collect()
    log(f'still {time.time() - t:.0f}s')
    t = time.time(); net = load_motion(); log(f'load {time.time() - t:.0f}s')
    if echo:
        from . import echo as still_echo
        still_echo.listen(net, still_echo.patches(shape), echo)

    def model(x, times):
        with torch.no_grad():
            return net(hidden_states=x, timestep=times, encoder_hidden_states=emb, return_dict=False)[0]

    lats = []
    for seed in seeds:
        t = time.time()
        g = torch.Generator().manual_seed(seed)
        lats.append(sampler.sample(model, first, shape, g, dtype=torch.bfloat16,
                                   on_step=lambda i, n: log(f'  seed {seed} step {i}/{n} {time.time() - t:.0f}s')))
        if keep_latents:
            torch.save(lats[-1], f'{os.path.splitext(out)[0]}-{seed}.lat.pt')
    del net, model
    gc.collect()
    vae = load_vae(); made = []
    for seed, lat in zip(seeds, lats):
        t = time.time()
        path = out if len(seeds) == 1 else f'{os.path.splitext(out)[0]}-{seed}.mp4'
        shots = decode(vae, lat)
        write(path, (color.hold(shots) if hold_color else shots)[settle:])
        made.append(path)
        log(f'pixels {time.time() - t:.0f}s -> {path}')
    log(f'total {time.time() - t0:.0f}s')
    return made
