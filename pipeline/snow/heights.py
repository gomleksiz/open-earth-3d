"""World height map for the Snowy mountains layer: Terrarium tiles (public elevation data) to viewer/heights.png,
2048 x 1024, one grey byte = 28 m, 0 = 300 m or lower. Usage: heights.py viewer/heights.png"""
import sys, zlib, struct, urllib.request as u
import numpy as np
from concurrent.futures import ThreadPoolExecutor
Z, N = 4, 16
def png(b):
    p, d = 8, b''
    while p < len(b):
        n, t = struct.unpack('>I4s', b[p:p+8])
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', b[p+8:p+18])
        if t == b'IDAT': d += b[p+8:p+8+n]
        p += 12 + n
    c = {2: 3, 6: 4}[ct]; r = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w*c+1); o = np.zeros((h, w*c), np.uint8); prev = np.zeros(w*c, int)
    for y in range(h):
        f, x = r[y, 0], r[y, 1:].astype(int)
        if f == 1:
            x = np.cumsum(x.reshape(w, c), 0).reshape(-1) & 255
        elif f == 2: x = (x + prev) & 255
        elif f >= 3:
            for i in range(w*c):
                a = x[i-c] if i >= c else 0; b_ = prev[i]; q = prev[i-c] if i >= c else 0
                if f == 3: v = (a + b_) >> 1
                else:
                    e = a + b_ - q; pa, pb, pc = abs(e-a), abs(e-b_), abs(e-q); v = a if pa <= pb and pa <= pc else b_ if pb <= pc else q
                x[i] = (x[i] + v) & 255
        o[y] = x; prev = x
    return o.reshape(h, w, c)
def tile(k):
    x, y = k % N, k // N; f = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'
    for _ in range(4):
        try: a = png(u.urlopen(f, timeout=40).read()).astype(float); return k, a[..., 0]*256 + a[..., 1] + a[..., 2]/256 - 32768
        except OSError: pass
    raise SystemExit('no ' + f)
M = np.zeros((N*256, N*256))
for k, a in ThreadPoolExecutor(8).map(tile, range(N*N)): M[k//N*256:k//N*256+256, k % N*256:k % N*256+256] = a
W, H = 2048, 1024; m = M.reshape(4096, 2048, 2); m = .6*m.mean(2) + .4*m.max(2); out = np.zeros((H, W))
for i in range(H):
    r = []
    for q in (.17, .5, .83):
        la = np.radians(np.clip(90 - (i+q)/H*180, -85, 85)); y = (1 - np.log(np.tan(la) + 1/np.cos(la))/np.pi)/2*4096; r.append(m[int(min(4095, y))])
    out[i] = .6*np.mean(r, 0) + .4*np.max(r, 0)
g = np.clip((out-300)/28, 0, 255).astype(np.uint8); g = np.where(g < 3, 0, g).astype(np.uint8)
d = np.zeros((H, W+1), np.uint8); d[:, 0] = 1; d[:, 1] = g[:, 0]; d[:, 2:] = g[:, 1:] - g[:, :-1]
ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t+b))
open(sys.argv[1], 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 0, 0, 0, 0)) + ch(b'IDAT', zlib.compress(d.tobytes(), 9)) + ch(b'IEND', b''))
for n, la, lo in (('Everest', 27.99, 86.93), ('Mont Blanc', 45.83, 6.86), ('Denver', 39.7, -105), ('Paris', 48.86, 2.3), ('Kilimanjaro', -3.07, 37.35)): print(n, int(out[int((90-la)/180*H), int((lo+180)/360*W)]))
