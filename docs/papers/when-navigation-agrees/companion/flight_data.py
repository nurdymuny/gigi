"""Project archived raw channels into the existing scored timeline.

The saved verdicts are deliberately not recomputed. Only position, time,
altitude and attitude fields for the visual replay are extracted and checked.
"""
from bisect import bisect_left, bisect_right
import csv
import gzip
import json
import math

R = 6371000.0
LAT = -35.363261
LON = 149.165230


class Stream:
    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda row: row['TimeUS'])
        self.times = [row['TimeUS'] / 1e6 for row in self.rows]

    def latest(self, t):
        i = bisect_right(self.times, t + 1e-9) - 1
        return None if i < 0 else self.rows[i]

    def nearest(self, t):
        i = bisect_left(self.times, t)
        choices = [j for j in (i-1, i) if 0 <= j < len(self.rows)]
        return self.rows[min(choices, key=lambda j: abs(self.times[j]-t))]


def close(a, b):
    assert abs(a-b) < 1e-6, (a, b)


def local(row, ground):
    return [R * math.radians(row['Lat']-LAT),
            R * math.cos(math.radians(LAT)) * math.radians(row['Lng']-LON),
            row['Alt']-ground]


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def attitude(row):
    # Cross-check the saved scalar-first quaternion against SIM's Euler fields.
    w, x, y, z = q = [row[k] for k in ('Q1', 'Q2', 'Q3', 'Q4')]
    assert abs(sum(v*v for v in q)-1) < 1e-5
    angles = [math.degrees(math.atan2(2*(w*x+y*z), 1-2*(x*x+y*y))),
              math.degrees(math.asin(max(-1, min(1, 2*(w*y-z*x))))),
              math.degrees(math.atan2(2*(w*z+x*y), 1-2*(y*y+z*z)))]
    for angle, field in zip(angles, ('Roll', 'Pitch', 'Yaw')):
        assert abs((angle-row[field]+180) % 360-180) < .03, (angle, field, row[field])
    return q


def raw_case(evidence, case, range_study):
    suffix = 'channels' if range_study else 'observations'
    raw = json.loads(gzip.decompress((evidence/f'{case}-{suffix}.json.gz').read_bytes()))
    receipt = json.loads((evidence/f'{case}-receipt.json').read_text())
    assert raw['case'] == case and raw['start_s'] == receipt['start_s']
    assert raw['raw_sha256'] == receipt['logs'][0]['sha256']
    series = {k: Stream(raw['channels'][k]) for k in ('SIM', 'POS', 'GPS')}
    ground = series['SIM'].rows[0]['Alt']
    fault = receipt.get('fault')
    return series, ground, raw['start_s'], None if fault is None else fault['at_s']-raw['start_s']


def pack_frame(sim, pos, gps, ok, ground, true_error, residual):
    a, b = local(sim, ground), local(pos, ground)
    g = local(gps, ground) if ok else None
    close(math.hypot(a[0]-b[0], a[1]-b[1]), true_error)
    if residual is not None:
        assert g is not None
        close(math.hypot(b[0]-g[0], b[1]-g[1]), residual)
    assert all(math.isfinite(v) for p in (a, b, g) if p for v in p)
    return [a, b, g, attitude(sim), sim['TimeUS'], pos['TimeUS'], gps['TimeUS'] if ok else None]


def pack_flight(e1, e2, e3):
    pilot, ranged = {}, {}
    for case in ('nominal', 'gps_loss', 'gps_bias'):
        s, ground, start, fault = raw_case(e1, case, False)
        for arm in ('native', '1hz'):
            out = []
            # The 1 Hz arm held the source sample delivered at each integer
            # elapsed second. This matching is only for the displayed position.
            for r in read_csv(e1/f'{case}-{arm}.csv'):
                t, elapsed = float(r['t']), float(r['elapsed'])
                sim = s['SIM'].nearest(t)
                pos = s['POS'].latest(t if arm == 'native' else start+math.floor(elapsed+1e-8))
                gps = s['GPS'].latest(t)
                close(abs(sim['TimeUS']/1e6-t), float(r['truth_dt']))
                for row, prefix in ((sim, 'true'), (pos, 'pos')):
                    assert row['Lat'] == float(r[prefix+'_lat'])
                    assert row['Lng'] == float(r[prefix+'_lon'])
                ok = r['gps_ok'] == 'True'
                assert ok == (gps is not None and gps['Status'] >= 3 and max(0, t-gps['TimeUS']/1e6) <= 1)
                out.append(pack_frame(sim, pos, gps, ok, ground, float(r['error_m']), float(r['d']) if r['d'] else None))
            assert len(out) == 115
            pilot[f'{case}-{arm}'] = dict(rows=out, fault=fault, ground=ground)
    for case in ('nominal', 'gps_bias', 'gps_bias_east'):
        s, ground, _, fault = raw_case(e2, case, True)
        out = []
        records = read_csv(e2/f'{case}-honest.csv')
        for r in records:
            t = int(r['sample_us'])/1e6
            sim, pos, gps = (s[k].latest(t) for k in ('SIM', 'POS', 'GPS'))
            assert sim['TimeUS'] == int(r['sample_us'])
            for row, prefix in ((sim, 'true'), (pos, 'pos')):
                xy = local(row, ground)
                close(xy[0], float(r[prefix+'_north_m']))
                close(xy[1], float(r[prefix+'_east_m']))
            ok = gps is not None and gps['Status'] >= 3 and max(0, t-gps['TimeUS']/1e6) <= 1
            d = float(r['gps_disagreement_m']) if r['gps_disagreement_m'] else None
            assert ok == (d is not None)
            out.append(pack_frame(sim, pos, gps, ok, ground, float(r['error_m']), d))
        assert len(out) == 115
        # All Study II and III arms of a given case reuse the same trajectory.
        for directory in (e2, e3):
            for path in sorted(directory.glob(f'{case}-*.csv')):
                for r, h in zip(read_csv(path), records, strict=True):
                    for field in ('sample_us', 'true_north_m', 'true_east_m', 'pos_north_m', 'pos_east_m', 'error_m'):
                        close(float(r[field]), float(h[field]))
        ranged[case] = dict(rows=out, fault=fault, ground=ground)
    print('PASS 1,035 archived 3D frames match the saved horizontal scores, position samples, and SIM attitudes')
    return dict(pilot=pilot, range=ranged)
