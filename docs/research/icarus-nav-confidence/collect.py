"""Local ArduCopter SITL collection only; no ICARUS commands to the vehicle."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import time

from pymavlink import mavutil

MAV = mavutil.mavlink
HOME = '-35.363261,149.165230,584,353'
PORT = 6070
PARAMS = {'LOG_DISARMED': 1, 'LOG_BITMASK': 65535, 'SIM_SPEEDUP': 1}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wsl_path(path):
    return '/mnt/' + path.drive[0].lower() + path.as_posix()[2:]


class Pilot:
    def __init__(self, conn):
        self.conn = conn
        self.last_heart = 0
        self.pos = None
        self.heart = None
        self.gps = None
        self.ekf = None
        self.messages = []

    def tick(self):
        if time.monotonic() - self.last_heart > 0.8:
            self.conn.mav.heartbeat_send(MAV.MAV_TYPE_GCS, MAV.MAV_AUTOPILOT_INVALID, 0, 0, 0)
            self.last_heart = time.monotonic()
        m = self.conn.recv_match(blocking=True, timeout=0.15)
        if m:
            if m.get_type() == 'GLOBAL_POSITION_INT': self.pos = m
            if m.get_type() == 'HEARTBEAT': self.heart = m
            if m.get_type() == 'GPS_RAW_INT': self.gps = m
            if m.get_type() == 'EKF_STATUS_REPORT': self.ekf = m
            if m.get_type() == 'STATUSTEXT':
                self.messages.append(m.text)
        return m

    def wait(self, pred, seconds, name):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            m = self.tick()
            if pred(m): return m
        raise RuntimeError(f'timeout: {name}; messages={self.messages[-15:]}')

    def param(self, name, value):
        self.conn.mav.param_set_send(self.conn.target_system, self.conn.target_component,
                                     name.encode(), value, MAV.MAV_PARAM_TYPE_REAL32)
        m = self.wait(lambda m: m and m.get_type() == 'PARAM_VALUE' and m.param_id == name,
                      5, name)
        if not math.isclose(m.param_value, value, rel_tol=1e-5, abs_tol=1e-8):
            raise RuntimeError(f'parameter mismatch {name}: {m.param_value} != {value}')
        return float(m.param_value)

    def command(self, command, *args):
        p = list(args) + [0] * (7-len(args))
        self.conn.mav.command_long_send(self.conn.target_system, self.conn.target_component, command, 0, *p)
        m = self.wait(lambda m: m and m.get_type() == 'COMMAND_ACK' and m.command == command, 8, str(command))
        if m.result not in (MAV.MAV_RESULT_ACCEPTED, MAV.MAV_RESULT_IN_PROGRESS):
            raise RuntimeError(f'command {command} rejected: {m.result}')

    def mode(self, name):
        mode = self.conn.mode_mapping()[name]
        self.conn.mav.set_mode_send(self.conn.target_system, MAV.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, mode)
        self.wait(lambda m: m and m.get_type() == 'HEARTBEAT' and m.custom_mode == mode, 10, name)

    def velocity(self):
        self.conn.mav.set_position_target_local_ned_send(0, self.conn.target_system, self.conn.target_component,
            MAV.MAV_FRAME_LOCAL_NED, 0x0DC7, 0,0,0, 4,0,0, 0,0,0, 0,0)


def collect(root, case, *, fault_override=None):
    binary, defaults = root/'arducopter', root/'copter.parm'
    assert sha(binary) == '89412e5cd95e592e345afb2dce5204cada0cd51fa01c8d05bc63771990c8df0d'
    assert sha(defaults) == '5e01345b45d1c6190b28bece5638bbdd4cf1cce35e05bbbf480ab24d2b51aa0e'
    out = root / 'flights' / case
    out.mkdir(parents=True, exist_ok=False)
    wp, wb, wd = map(wsl_path, (out, binary, defaults))
    import shlex
    # Keep SITL's EEPROM and logger on a native Linux filesystem. The first
    # startup on the Windows mount exited before sending a heartbeat.
    native = subprocess.check_output(['wsl','-d','Ubuntu','--','mktemp','-d','/tmp/icarus-sitl.XXXXXX'],text=True).strip()
    subprocess.run(['wsl','-d','Ubuntu','--','cp',wb,native+'/arducopter'],check=True)
    subprocess.run(['wsl','-d','Ubuntu','--','cp',wd,native+'/copter.parm'],check=True)
    args = [native+'/arducopter', '-w', '-S', '-I31', '--model', 'quad', '--speedup', '1', '--home', HOME, '--defaults', native+'/copter.parm']
    # The shell must remain the immediate parent of SITL, because its scheduler
    # checks kill(parent_pid, 0). Avoid a second shell living only for `cd && ...`.
    command = f'cd {shlex.quote(native)} || exit 2; ' + shlex.join(args) + f' & child=$!; echo "$child" > {shlex.quote(wp)}/sitl.pid; wait "$child"'
    receipt = {'case':case, 'binary_sha256':sha(binary),'defaults_sha256':sha(defaults),'home':HOME,'params':{},'complete':False}
    with (out/'sitl.txt').open('w', encoding='utf-8') as log:
        p = subprocess.Popen(['wsl','-d','Ubuntu','--exec','bash','-lc',command], stdout=log, stderr=subprocess.STDOUT)
        conn = None
        try:
            # Connect only to the local WSL2 VM. No external telemetry endpoint.
            ip = subprocess.check_output(['wsl','-d','Ubuntu','--','hostname','-I'],text=True).split()[0]
            deadline = time.monotonic() + 35
            while time.monotonic() < deadline:
                if p.poll() is not None: raise RuntimeError('SITL exited before connection')
                try:
                    conn = mavutil.mavlink_connection(f'tcp:{ip}:{PORT}', source_system=255, retries=0)
                    break
                except OSError:
                    time.sleep(0.5)
            if conn is None: raise RuntimeError('could not connect to local SITL')
            h = None
            deadline = time.monotonic()+20
            while time.monotonic()<deadline:
                if p.poll() is not None: raise RuntimeError(f'SITL exited before heartbeat, status {p.returncode}')
                h = conn.recv_match(type='HEARTBEAT',blocking=True,timeout=0.5)
                if h: break
            if h is None or h.autopilot != MAV.MAV_AUTOPILOT_ARDUPILOTMEGA: raise RuntimeError('no ArduPilot heartbeat')
            pilot = Pilot(conn)
            for name, value in PARAMS.items(): receipt['params'][name] = pilot.param(name, value)
            conn.mav.request_data_stream_send(conn.target_system,conn.target_component,MAV.MAV_DATA_STREAM_ALL,10,1)
            pilot.wait(lambda m: pilot.gps is not None and pilot.gps.fix_type >=3 and pilot.pos is not None,45,'GPS fix and position')
            # Wait for native estimator position validity, not a fixed delay or forced arming.
            pilot.command(MAV.MAV_CMD_SET_MESSAGE_INTERVAL,193,200000)
            pilot.wait(lambda m: pilot.ekf is not None and (pilot.ekf.flags & MAV.EKF_POS_HORIZ_ABS) and (pilot.ekf.flags & MAV.EKF_ATTITUDE),90,'EKF absolute horizontal position')
            pilot.mode('GUIDED')
            pilot.command(MAV.MAV_CMD_COMPONENT_ARM_DISARM,1)
            pilot.wait(lambda m: m and m.get_type()=='HEARTBEAT' and m.base_mode & MAV.MAV_MODE_FLAG_SAFETY_ARMED,10,'armed')
            pilot.command(MAV.MAV_CMD_NAV_TAKEOFF,0,0,0,0,0,0,15)
            pilot.wait(lambda m: pilot.pos is not None and pilot.pos.relative_alt >= 14000,40,'takeoff')
            start = pilot.pos.time_boot_ms / 1000
            receipt['start_s'] = start
            receipt['start_relative_alt_m'] = pilot.pos.relative_alt/1000
            pilot.velocity()
            last_v = start
            deadline = time.monotonic() + 65
            while time.monotonic() < deadline:
                pilot.tick()
                now = pilot.pos.time_boot_ms / 1000
                if case != 'nominal' and now >= start+5 and 'fault' not in receipt:
                    name, value = fault_override if fault_override is not None else (('SIM_GPS_DISABLE',1) if case=='gps_loss' else ('SIM_GPS_GLITCH_X',math.degrees(15/6371000)))
                    receipt['fault'] = {'requested':value,'param':name,'at_s':now,'ack':pilot.param(name,value)}
                if now >= start+25:
                    receipt['end_s'] = now
                    receipt['complete'] = True
                    break
                if now-last_v >= 0.25:
                    pilot.velocity(); last_v=now
            if not receipt['complete']: raise RuntimeError('incomplete 25 s flight')
            if case != 'nominal' and 'fault' not in receipt: raise RuntimeError('missing fault acknowledgment')
            receipt['end_mode'] = pilot.heart.custom_mode if pilot.heart else None
            receipt['status_messages'] = pilot.messages
            # Stop the isolated simulation process (not a real aircraft).
            receipt['termination'] = 'local simulated process shutdown'
        except Exception as exc:
            receipt['error'] = repr(exc)
            if 'pilot' in locals(): receipt['status_messages'] = pilot.messages
            raise
        finally:
            if conn: conn.close()
            pidfile = out/'sitl.pid'
            if pidfile.exists() and p.poll() is None:
                pid = int(pidfile.read_text().strip())
                subprocess.run(['wsl','-d','Ubuntu','--','kill','-INT',str(pid)], timeout=10, check=False)
                try: p.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    subprocess.run(['wsl','-d','Ubuntu','--','kill','-TERM',str(pid)],timeout=10,check=False)
                    p.wait(timeout=12)
            receipt['exit_status'] = p.poll()
            subprocess.run(['wsl','-d','Ubuntu','--','bash','-lc',f'if [ -d {shlex.quote(native)}/logs ]; then cp -r {shlex.quote(native)}/logs {shlex.quote(wp)}/; fi'],check=True)
            receipt['logs'] = [{'name':str(f.relative_to(out)).replace('\\','/'),'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(out.rglob('*')) if f.is_file() and f.suffix.lower()=='.bin' and f.name!='eeprom.bin']
            (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('root',type=Path)
    cli.add_argument('case',choices=['nominal','gps_loss','gps_bias'])
    a=cli.parse_args()
    collect(a.root.resolve(),a.case)
