#!/usr/bin/env python3
"""sync_score: the research-standard lip-sync judge (SyncNet, as in the Wav2Lip / LatentSync papers).

For each video (must carry its own audio track): face track -> SyncNet ->
  LSE-C (sync confidence, HIGHER is better), LSE-D (audio-visual distance, LOWER is better), offset (frames, 0 = in sync).
Real footage of people talking scores LSE-C ~7-8; commercial lip-sync tools ~6-9.

  ~/.venvs/jv/bin/python social/studio/talk/sync_score.py a.mp4 b.mp4 ...
"""
import json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('LATENTSYNC', os.path.expanduser('~/.cache/latentsync/LatentSync'))
sys.path.insert(0, os.path.join(HERE, 'latentsync_shim'))
sys.path.insert(1, REPO)


def main(paths):
    paths = [os.path.abspath(p) for p in paths]
    os.chdir(REPO)
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    from eval.syncnet import SyncNetEval
    from eval.syncnet_detect import SyncNetDetector
    net = SyncNetEval(device='cpu')
    net.loadParameters('checkpoints/auxiliary/syncnet_v2.model')
    out = {}
    for p in paths:
        work = tempfile.mkdtemp(prefix='sync_')
        det_dir = os.path.join(work, 'detect')
        det = SyncNetDetector(device='cpu', detect_results_dir=det_dir)
        det(video_path=p, min_track=40)
        crops = sorted(os.listdir(os.path.join(det_dir, 'crop')))
        if not crops:
            out[os.path.basename(p)] = {'error': 'no face track'}
            continue
        res = [net.evaluate(video_path=os.path.join(det_dir, 'crop', c), temp_dir=os.path.join(work, 't')) for c in crops]
        off, dist, conf = res[0]
        out[os.path.basename(p)] = {'LSE_C': round(conf, 3), 'LSE_D': round(dist, 3), 'offset': off}
        print(os.path.basename(p), out[os.path.basename(p)], flush=True)
        shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(out))


if __name__ == '__main__':
    main(sys.argv[1:])
