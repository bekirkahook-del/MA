"""Keep the hero on model: every frame looks harder at the still.

In self-attention each patch of the clip gathers information from every other patch. Listing the still's patches n more
times gives them (1 + n) times the say, which is the same as adding log(1 + n) to their scores. No weights change, and
it costs a few percent of time. `where` limits the echo to some patches, such as the face.
"""
import torch
from diffusers.models.attention_dispatch import dispatch_attention_fn


def turn(x, cos, sin):
    """Rotary position code, same numbers as diffusers' WanAttnProcessor."""
    a, b = x.unflatten(-1, (-1, 2)).unbind(-1)
    c, s = cos[..., 0::2], sin[..., 1::2]
    return torch.stack((a * c - b * s, a * s + b * c), -1).flatten(-2).type_as(x)


class Echo:
    """Self-attention for a Wan block. where: still patch numbers to repeat; n = 0 gives the stock result."""
    _attention_backend = None
    _parallel_config = None

    def __init__(self, where, n):
        self.where, self.n = where, n

    def __call__(self, attn, hidden_states, encoder_hidden_states=None, attention_mask=None, rotary_emb=None):
        q = attn.norm_q(attn.to_q(hidden_states)).unflatten(2, (attn.heads, -1))
        k = attn.norm_k(attn.to_k(hidden_states)).unflatten(2, (attn.heads, -1))
        v = attn.to_v(hidden_states).unflatten(2, (attn.heads, -1))
        if rotary_emb is not None:
            q, k = turn(q, *rotary_emb), turn(k, *rotary_emb)
        if self.n:
            k = torch.cat([k] + [k[:, self.where]] * self.n, 1)
            v = torch.cat([v] + [v[:, self.where]] * self.n, 1)
        out = dispatch_attention_fn(q, k, v, attn_mask=attention_mask, dropout_p=0.0, is_causal=False)
        return attn.to_out[1](attn.to_out[0](out.flatten(2, 3).type_as(q)))


def patches(shape, box=None, patch=2):
    """Still patch numbers inside box (x0, y0, x1, y1 as shares of the picture); the whole still without one."""
    h, w = shape[1] // patch, shape[2] // patch
    grid = torch.arange(h * w).view(h, w)
    if box:
        x0, y0, x1, y1 = box
        grid = grid[int(y0 * h):max(int(y0 * h) + 1, -int(-y1 * h // 1)), int(x0 * w):max(int(x0 * w) + 1, -int(-x1 * w // 1))]
    return grid.reshape(-1)


def listen(net, where, n):
    for b in net.blocks:
        b.attn1.processor = Echo(where, n)
