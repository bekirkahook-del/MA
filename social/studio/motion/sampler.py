"""Few-step sampler for FastWan 2.2 5B. Pure tensor math: no model files, so it is unit tested (test_motion.py).

The model was distilled (DMD) to jump straight to a clean clip at three noise levels. Each step: guess the clean clip,
then mix fresh noise back in at the next, lower level. The still is frame 1 and is never noised: it goes back in
before and after every step, and its tokens are told "time 0" (already clean). That is what keeps Jake on model.
"""
import torch

STEPS = (1000, 757, 522)          # the noise levels it was trained at (FastVideo model card)


def grid(width, height, frames, spatial=16, temporal=4):
    """Pixels -> latent size. Sides must divide by 32 (16x VAE, 2x2 patches); frames must be 4k+1."""
    if width % 32 or height % 32:
        raise ValueError(f'{width}x{height}: both sides must divide by 32')
    if (frames - 1) % temporal:
        raise ValueError(f'{frames} frames: must be 4k+1')
    return (frames - 1) // temporal + 1, height // spatial, width // spatial


def fit_frames(need, lo=17, hi=121):
    """Smallest 4k+1 count that covers `need`, inside what the model was trained on."""
    n = -(-(max(1, need) - 1) // 4) * 4 + 1
    return min(max(n, lo), hi)


def token_times(t, shape, patch=2):
    """One time per token: 0 for the still's tokens, t for every other frame."""
    f, h, w = shape
    per = (h // patch) * (w // patch)
    out = torch.full((1, f * per), float(t))
    out[:, :per] = 0
    return out


def sample(model, still, shape, generator, steps=STEPS, dtype=torch.float32, on_step=None):
    """model(x, times) -> velocity. still: (1, C, 1, h, w) clean latent. Returns the clean latent clip."""
    c = still.shape[1]
    f, h, w = shape

    def noise():
        return torch.randn((1, c, f, h, w), generator=generator, dtype=torch.float32)

    x = noise()
    for i, t in enumerate(steps):
        x[:, :, :1] = still
        v = model(x.to(dtype), token_times(t, shape)).float()
        clean = x - (t / 1000.0) * v
        clean[:, :, :1] = still
        if i + 1 < len(steps):
            s = steps[i + 1] / 1000.0
            x = (1 - s) * clean + s * noise()
        else:
            x = clean
        if on_step:
            on_step(i + 1, len(steps))
    return x
