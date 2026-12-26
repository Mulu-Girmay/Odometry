from pathlib import Path
import numpy as np
from rosbags.highlevel import AnyReader
from rosbags.typesys import Stores, get_typestore

home = Path.home()
out = home / 'Odometry/results'
store = get_typestore(Stores.ROS2_HUMBLE)

def read(bag, topic):
    with AnyReader([bag], default_typestore=store) as r:
        conns = [c for c in r.connections if c.topic == topic]
        for c, _, raw in r.messages(connections=conns):
            m = r.deserialize(raw, c.msgtype)
            yield m.header.stamp.sec + m.header.stamp.nanosec * 1e-9, m

# GPS: latitude/longitude to local metres (east, north, up)
fixes = [(t, m.latitude, m.longitude, m.altitude, m.position_covariance[0])
         for t, m in read(home / 'datasets/park_dataset.bag', '/gps/fix')
         if m.status.status >= 0 and np.isfinite(m.latitude)]
t, lat, lon, alt, cov = map(np.array, zip(*fixes))
a, e2 = 6378137.0, 6.69437999014e-3
p = np.radians(lat[0])
w = 1 - e2 * np.sin(p) ** 2
north = np.radians(lat - lat[0]) * (a * (1 - e2) / w ** 1.5 + alt[0])
east = np.radians(lon - lon[0]) * (a / w ** 0.5 + alt[0]) * np.cos(p)
with open(out / 'gps.tum', 'w') as f:
    for row in zip(t, east, north, alt - alt[0]):
        f.write('%.6f %.4f %.4f %.4f 0 0 0 1\n' % row)

n = 0
with open(out / 'fastlio.tum', 'w') as f:
    for stamp, m in read(out / 'full_run', '/Odometry'):
        x, q = m.pose.pose.position, m.pose.pose.orientation
        f.write('%.6f %f %f %f %f %f %f %f\n' % (stamp, x.x, x.y, x.z, q.x, q.y, q.z, q.w))
        n += 1

print('GPS fixes:', len(t), ' median GPS std (m):', np.sqrt(np.median(cov)))
print('Poses:', n)
print('GPS time:', t[0], t[-1])
