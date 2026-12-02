"""Projected major-axis audit. Run beside the five hash-pinned source AVIs."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
REV = '95e8b244330ed81db4b37be5c242706c6f2ea080'
BASE = f'https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments/resolve/{REV}/ELL_r06/experiments/Rep_0p02/above'
HASHES = (
    '073e1e797c85f42da133a0c461131966ea6a99e87e2637b617dea569046bc190',
    '4ea4bf209e74b8011b52a28f0ba021912cfdd71c99a50879e549bb0962078025',
    '81eccf41329354f72a34e4c3e8f9fd68bca1a377fab92f4e522724de87e5db26',
    'f79f2ff0c45770259d0c18deff568d0563aebc88d9c215f6f7304df43baae317',
    '5e37d4a7b9f960b45fcc34b6f4570da95238079711751479fd2d6ecec610eca5',
)
THRESHOLDS = (75, 100, 125)
FLOOR = .02


def segment(image, threshold):
    labels, count = ndimage.label(image >= threshold)
    if not count:
        return None
    sizes = np.bincount(labels.ravel())[1:]
    idx = np.argmax(sizes)
    if sizes[idx] < .95*sizes.sum():
        return None
    mask = ndimage.binary_fill_holes(labels == idx+1)
    area = mask.sum()
    if area < 80 or area > .65*mask.size or (mask[:2].any() or mask[-2:].any()
                                             or mask[:, :2].any() or mask[:, -2:].any()):
        return None
    return mask


def moments(mask, pixel_size=1):
    row, col = np.nonzero(mask)
    xy = pixel_size*np.column_stack((col, -row))
    center = xy.mean(axis=0)
    offset = xy-center
    cov = offset.T @ offset / len(xy)
    trace = np.trace(cov)
    w = (cov[0, 0]-cov[1, 1]+2j*cov[0, 1])/trace
    return dict(w=w, trace=trace, area=len(xy), center=center, cov=cov)


def spans(valid):
    cuts = np.flatnonzero(np.diff(np.r_[False, valid, False]))
    return [(int(a), int(b)) for a, b in zip(cuts[::2], cuts[1::2])]


def ray_crossings(z):
    for k, (a, b) in enumerate(zip(z, z[1:])):
        sign = int(a.imag <= 0 < b.imag) - int(b.imag <= 0 < a.imag)
        if sign:
            f = -a.imag/(b.imag-a.imag)
            x = (1-f)*a.real+f*b.real
            if x > 0:
                yield k, f, x, sign


def certify(z, errors, frames, traces, max_gap=1):
    z, errors, frames = np.asarray(z), np.asarray(errors), np.asarray(frames)
    if len(z) < 3 or not np.isfinite(z).all() or not np.isfinite(errors).all():
        return dict(status='missing measurement')
    if np.any(np.diff(frames) <= 0) or np.any(np.diff(frames) > max_gap+1e-9):
        return dict(status='frame gap')
    a, b = z, np.roll(z, -1)
    chord = float(abs(z[-1]-z[0]))
    trace_delta = float(abs(traces[0]-traces[1])/np.mean(traces))
    out = dict(chord=chord, trace_delta=trace_delta)
    if chord > .04:
        return dict(out, status='endpoint mismatch')
    if not np.isfinite(trace_delta) or trace_delta > .10:
        return dict(out, status='trace mismatch')
    v = b-a
    frac = np.divide(-(a.conj()*v).real, abs(v)**2, out=np.zeros(len(a)), where=v != 0)
    min_r = abs(a+np.clip(frac, 0, 1)*v)
    clearance = min_r - np.maximum(errors, np.roll(errors, -1))
    out['clearance'] = float(clearance.min())
    if clearance.min() <= FLOOR:
        return dict(out, status='axis unresolved')
    turn = np.angle(a.conj()*b)
    out['max_step_deg'] = float(np.rad2deg(abs(turn).max()))
    if abs(turn).max() >= np.pi/3:
        return dict(out, status='large phase step')
    n = int(round(turn.sum()/(2*np.pi)))
    rays = sum(sign for _, _, _, sign in ray_crossings(np.r_[z, z[:1]]))
    if rays != n or abs(turn.sum()-2*np.pi*n) > 1e-9:
        raise ArithmeticError('winding oracles disagree')
    return dict(out, status='passed', winding=n, ray_winding=rays, reverses=bool(n % 2))


def interval(z, err, trace, h, j):
    i, fi, xi, _ = h
    k, fk, xk, _ = j
    raw = np.arange(i+1, k+1)
    f = np.r_[i+fi, raw, k+fk]
    p = np.r_[complex(xi), z[raw], complex(xk)]
    e = np.r_[max(err[i:i+2]), err[raw], max(err[k:k+2])]
    keep = np.r_[True, np.diff(f) > 0]
    return p[keep], e[keep], f[keep], tuple(np.interp(f[[0, -1]], np.arange(len(trace)), trace))


def recurrence(z, err, trace, valid):
    for a, b in spans(valid):
        hits = [(a+k, f, x, sign) for k, f, x, sign in ray_crossings(z[a:b])]
        for h, j in zip(hits, hits[1:]):
            if h[3] != j[3]:
                continue
            p, e, f, t = interval(z, err, trace, h, j)
            y = certify(p, e, f, t)
            y.update(start_frame=float(f[0]), end_frame=float(f[-1]))
            if y['status'] == 'passed':
                stride_checks = {}
                for stride in (2, 4):
                    take = np.unique(np.r_[0:len(f):stride, len(f)-1])
                    stride_checks[str(stride)] = certify(p[take], e[take], f[take], t, max_gap=stride)
                y['strides'] = stride_checks
                y['reversed_time'] = certify(p[::-1], e[::-1], f[-1]-f[::-1], t[::-1])
            yield y


def curvature(z, stride):
    result = np.full(len(z), np.nan)
    if len(z) <= 2*stride:
        return result
    a, b, c = z[:-2*stride], z[stride:-stride], z[2*stride:]
    ab, bc, ac = b-a, c-b, c-a
    consecutive = np.isfinite(z).all() or np.lib.stride_tricks.sliding_window_view(np.isfinite(z), 2*stride+1).all(axis=1)
    valid = (abs(ab) > .005) & (abs(bc) > .005) & (abs(ac) > .005) & consecutive
    result[stride:-stride][valid] = (2*(ab.conj()*ac).imag/(abs(ab)*abs(bc)*abs(ac)+1e-300))[valid]
    return result


def video(run):
    path = ROOT/f'run-{run}.avi'
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    if digest != HASHES[run-1]:
        raise ValueError(f'checksum mismatch: {path}')
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,nb_frames,avg_frame_rate', '-of', 'json', str(path)]))['streams'][0]
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:v:0',
                                  '-fps_mode', 'passthrough', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'])
    frames = np.frombuffer(raw, dtype='uint8').reshape(-1, info['height'], info['width'])
    if len(frames) != int(info['nb_frames']):
        raise ValueError('decode did not preserve declared frame count')
    return frames, dict(info, sha256=digest, url=f'{BASE}/outpy_9_{run}.avi')


def run_audit(run):
    frames, info = video(run)
    # Columns: real(w), imag(w), threshold spread, trace, area, centroid x, centroid y.
    data = np.full((len(frames), 7), np.nan)
    for k, frame in enumerate(frames):
        masks = [segment(frame, t) for t in THRESHOLDS]
        if any(x is None for x in masks):
            continue
        lo, mid, hi = [moments(x) for x in masks]
        w = mid['w']
        data[k] = [w.real, w.imag, max(abs(w-lo['w']), abs(w-hi['w'])),
                   mid['trace'], mid['area'], *mid['center']]
    real, imag, er, trace, *_ = data.T
    z = real+1j*imag
    valid = np.isfinite(z)
    orientable = valid & (np.abs(z)-er > FLOOR)
    phase = np.full(len(data), np.nan)
    for a, b in spans(orientable):
        jumps = np.flatnonzero(np.abs(np.angle(z[a:b-1].conj()*z[a+1:b])) >= np.pi/3)+a+1
        cuts = np.r_[a, jumps, b]
        for i, j in zip(cuts, cuts[1:]):
            phase[i:j] = np.unwrap(np.angle(z[i:j]))/2
    curv = [curvature(np.where(orientable, z, complex(np.nan)), s) for s in (4, 8, 16)]
    with (ROOT/f'measured-{run}.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(('frame', 'w_real', 'w_imag', 'threshold_spread', 'trace_px2', 'area_px',
                         'center_x_px', 'center_y_up_px', 'axis_deg_lift', 'curvature_4', 'curvature_8', 'curvature_16'))
        writer.writerows(np.column_stack((np.arange(len(data)), data, np.rad2deg(phase), *curv)))
    candidates = list(recurrence(z, er, trace, valid))
    ranges = [float(np.rad2deg(np.ptp(phase[a:b]))) for a, b in spans(np.isfinite(phase))]
    double = None
    if run == 1 and len(candidates) >= 2 and all(x['status'] == 'passed' for x in candidates[:2]):
        h, j, k = list(ray_crossings(z))[:3]
        p, e, f, t = interval(z, er, trace, h, k)
        double = dict(certify(p, e, f, t), start_frame=float(f[0]), end_frame=float(f[-1]))
    finite = np.abs(z[valid])
    return dict(run=run, source=info, frames=len(data), valid=int(valid.sum()),
                unresolved_axis_frames=int((valid & ~orientable).sum()),
                rejected_spans=spans(~valid), first_double=double,
                max_axis_excursion_deg=max(ranges, default=0.),
                abs_w_range=[float(finite.min()), float(finite.max())] if finite.size else None,
                threshold_max=float(np.nanmax(er)) if finite.size else None, candidates=candidates)


if __name__ == '__main__':
    results = []
    for run in range(1, 6):
        result = run_audit(run)
        results.append(result)
        print(json.dumps(result, allow_nan=False), flush=True)
    (ROOT/'results.json').write_text(json.dumps(results, indent=2, allow_nan=False)+'\n', encoding='utf-8')
