"""Replay the no-go decisions and verify published diagnostic assets."""
import hashlib
import json

import numpy as np
from PIL import Image

from paired import HASHES, ROOT, SIDE, sync_scores


def main():
    x = json.loads((ROOT/'stereo-results.json').read_text())
    assert [r['top']['sha256'] for r in x] == list(HASHES)
    assert [r['side']['sha256'] for r in x] == list(SIDE)
    assert all(r['top']['regular'] and r['side']['regular'] for r in x)
    assert [(int(r['top']['nb_frames']),int(r['side']['nb_frames'])) for r in x] == [(345,345),(362,358),(309,301),(595,586),(813,808)]
    assert sum(r['projected_pass'] for r in x)==sum(len(r['projected_windows']) for r in x)==74
    assert all(not r['sync']['pass'] and not r['windows'] for r in x)
    assert all(r['sync']['status']=='frame count mismatch' for r in x[1:])
    r = x[0]; thirds=r['sync']['blocks']
    assert all(q['best']==0 for q in thirds)
    assert [q['margin']>=.015 for q in thirds]==[True,True,True,False]
    assert np.isclose(thirds[3]['margin'],.012132801165697593)

    o=np.load(ROOT/'pair-1-observations.npz'); a,b=o['above'][1],o['side'][1]
    assert sync_scores(a[:115,0],b[:115,0])['pass']
    shifted=sync_scores(a[:115,0],np.roll(b[:115,0],1))
    assert not shifted['pass'] and shifted['blocks'][0]['best']==1

    d=r['diagnostic']['intervals']; assert len(d)==3
    for w in d:
        fit=w['display']; assert fit['status']=='diagnostic only'
        path=np.array(fit['axis']); assert np.allclose(np.linalg.norm(path,axis=1),1)
        ends=np.array(fit['endpoint_axis']); dot=ends[0]@ends[1]
        assert np.isclose(np.rad2deg(np.arccos(abs(dot))),fit['line_deg'])
        assert w['gated_fit']['verdict']=='variant disagreement'
    assert d[0]['display']['max_residual']>.10
    assert d[1]['gated_fit']['octant_outcomes']==['odd return','open in 3D']
    assert len(d[2]['display']['frames'])==61

    for name in ('stereo-turn.png','stereo-clock.png'):
        with Image.open(ROOT/name) as im:
            im.verify()
        with Image.open(ROOT/name) as im:
            assert im.width>1600 and np.asarray(im.convert('L')).std()>10
    names=['SPEC.md','README.md','paired.py','test_stereo.py','figures_stereo.py','verify_stereo.py',
           'stereo-results.json','pair-1-observations.npz','stereo-turn.png','stereo-clock.png']
    manifest=dict(status='passed replay; 3D answer unresolved',previous_2D_windows=74,accepted_3D_windows=0,
                  actual_shift_control_best=shifted['blocks'][0]['best'],
                  sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'verification.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('PASS: five pair decisions; 74 held windows; measured +1-frame shift rejected; three diagnostic paths and two figures verified')


if __name__=='__main__':
    main()
