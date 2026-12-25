"""Latents -> frames for the Wan 2.2 VAE, laid out for a CPU.

Same weights and same maths as diffusers' WanDecoder3d (test_motion.py checks the two agree). What changes is memory:
frames stay (time, channels, height, width) in channels-last from the first layer to the last, so the chip spends its
time on the convolutions instead of on moving data around. Works on one latent frame at a time (1 frame out for the
first, 4 for each after it) and remembers the last two frames each layer saw, which is all a causal layer needs.
"""
import torch
import torch.nn.functional as F

CL = torch.channels_last


class Conv:
    """Causal 3D convolution as one 2D convolution over stacked neighbour frames."""

    def __init__(self, m, dtype):
        o, c, kt, kh, kw = m.weight.shape
        self.kt, self.pad = kt, (kh // 2, kw // 2)
        self.w = m.weight.transpose(1, 2).reshape(o, kt * c, kh, kw).to(dtype).contiguous(memory_format=CL)
        self.b = m.bias.to(dtype)
        self.past = None

    def __call__(self, x):
        n = self.kt - 1
        if n:
            if self.past is None:
                self.past = x.new_zeros((n, *x.shape[1:])).contiguous(memory_format=CL)
            f = torch.cat([self.past, x])
            self.past = f[-n:].clone(memory_format=CL)
            x = torch.cat([f[i:i + x.shape[0]] for i in range(self.kt)], 1)
        return F.conv2d(x, self.w, self.b, padding=self.pad)


class Norm:
    """Scale every pixel's channel vector to length one, then by a learned weight per channel."""

    def __init__(self, m, dtype):
        self.g = (m.gamma.float().flatten() * m.scale).to(dtype).view(1, -1, 1, 1)

    def __call__(self, x):
        n = torch.linalg.vector_norm(x, dim=1, keepdim=True, dtype=torch.float32).clamp_min(1e-12)
        return x.mul(n.reciprocal_().to(x.dtype)).mul_(self.g)


class Res:
    def __init__(self, m, dtype):
        self.n1, self.c1, self.n2, self.c2 = Norm(m.norm1, dtype), Conv(m.conv1, dtype), Norm(m.norm2, dtype), Conv(m.conv2, dtype)
        self.skip = Conv(m.conv_shortcut, dtype) if hasattr(m.conv_shortcut, 'weight') else None

    def __call__(self, x):
        y = self.c1(F.silu(self.n1(x), inplace=True))
        y = self.c2(F.silu(self.n2(y), inplace=True))
        return y.add_(self.skip(x) if self.skip else x)


class Attn:
    def __init__(self, m, dtype):
        self.n, self.m = Norm(m.norm, dtype), m.to(dtype)

    def __call__(self, x):
        t, c, h, w = x.shape
        q, k, v = self.m.to_qkv(self.n(x)).flatten(2).transpose(1, 2).contiguous().chunk(3, -1)
        y = F.scaled_dot_product_attention(q[:, None], k[:, None], v[:, None])[:, 0].transpose(1, 2).reshape(t, c, h, w)
        return self.m.proj(y).add_(x)


def weave(parts):
    """[first half-steps, second half-steps] -> one clip in time order."""
    return torch.stack(parts, 1).flatten(0, 1).contiguous(memory_format=CL)


class Up:
    """Residual blocks, then double the picture (and, in two of the three stages, the frame rate)."""

    def __init__(self, m, dtype):
        self.res = [Res(r, dtype) for r in m.resnets]
        self.up = m.upsampler
        if self.up is None:
            return
        s = m.avg_shortcut
        self.time = Conv(self.up.time_conv, dtype) if s.factor_t == 2 else None
        self.conv = self.up.resample[1].to(dtype).to(memory_format=CL)
        # which input channel feeds each output channel/row/column, per half-step (DupUp3D written as a lookup)
        o = torch.arange(s.out_channels * s.factor) // s.repeats
        o = o.view(s.out_channels, s.factor_t, s.factor_s ** 2)
        self.pick = [o[:, a].reshape(-1) for a in range(s.factor_t)]

    def shortcut(self, x, first):
        halves = [F.pixel_shuffle(x[:, p], 2) for p in (self.pick[-1:] if first else self.pick)]
        return halves[0] if len(halves) == 1 else weave(halves)

    def __call__(self, x, first):
        y = x
        for r in self.res:
            y = r(y)
        if self.up is None:
            return y
        if self.time is not None and not first:            # the very first frame is never doubled in time
            y = weave(self.time(y).chunk(2, 1))
        y = self.conv(F.interpolate(y, scale_factor=2, mode='nearest'))
        return y.add_(self.shortcut(x, first))


class Decoder:
    def __init__(self, vae, dtype=torch.bfloat16):
        d = vae.decoder
        self.dtype = dtype
        self.post, self.head = Conv(vae.post_quant_conv, dtype), Conv(d.conv_in, dtype)
        mid = d.mid_block
        self.mid = [Res(mid.resnets[0], dtype)]
        for a, r in zip(mid.attentions, mid.resnets[1:]):
            self.mid += [Attn(a, dtype), Res(r, dtype)]
        self.ups = [Up(u, dtype) for u in d.up_blocks]
        self.norm, self.tail = Norm(d.norm_out, dtype), Conv(d.conv_out, dtype)
        p = vae.config.patch_size or 1
        self.patch = p
        self.order = torch.tensor([c * p * p + col * p + row for c in range(3) for row in range(p) for col in range(p)])

    @torch.no_grad()
    def __call__(self, lat):
        """lat (1, C, T, h, w), already un-normalised -> yields float frames (3, H, W) in -1..1."""
        for c in self._convs():
            c.past = None
        for i in range(lat.shape[2]):
            x = lat[0, :, i:i + 1].transpose(0, 1).to(self.dtype).contiguous(memory_format=CL)
            x = self.head(self.post(x))
            for m in self.mid:
                x = m(x)
            for u in self.ups:
                x = u(x, i == 0)
            x = self.tail(F.silu(self.norm(x), inplace=True)).float()
            yield from F.pixel_shuffle(x[:, self.order], self.patch).clamp_(-1, 1)

    def _convs(self):
        todo = [self.post, self.head, self.tail]
        for r in [m for m in self.mid if isinstance(m, Res)] + [r for u in self.ups for r in u.res]:
            todo += [r.c1, r.c2] + ([r.skip] if r.skip else [])
        return todo + [u.time for u in self.ups if getattr(u, 'time', None) is not None]
