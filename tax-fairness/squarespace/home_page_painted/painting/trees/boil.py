"""Boil downloaded tree models down to what the painter needs: one mark per leaf spray (place, direction, face, size) and the limbs as plain triangles.
python -I boil.py MODELS_FOLDER NAME ...      reads MODELS_FOLDER/NAME/model.gltf (with its .bin beside it), writes NAME.npz next to this script"""
import json, os, sys, time, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D, O = os.path.join(sys.argv[1], ''), os.path.join(os.environ['TFC_WORK'], 'trees', '')
KIND = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def parts(n):
    g = json.load(open(D+n+'/model.gltf'))
    bufs = [np.memmap(D+n+'/'+b['uri'], np.uint8, 'r') for b in g['buffers']]

    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t, c = KIND[a['componentType']], WIDE[a['type']]
        o = v.get('byteOffset', 0)+a.get('byteOffset', 0); s = v.get('byteStride', 0); z = np.dtype(t).itemsize*c; b = bufs[v['buffer']]
        assert not s or s == z, 'interleaved'
        return np.frombuffer(b[o:o+a['count']*z].tobytes(), t).reshape(-1, c)
    for x in g['nodes']:
        if 'mesh' not in x: continue
        for p in g['meshes'][x['mesh']]['primitives']:
            yield x['name'], g['materials'][p['material']]['name'], acc(p['attributes']['POSITION']).astype(np.float32), acc(p['indices']).reshape(-1, 3).astype(np.int64)


def pieces(nv, f):
    i = np.concatenate([f[:, 0], f[:, 1]]); j = np.concatenate([f[:, 1], f[:, 2]])
    return connected_components(coo_matrix((np.ones(len(i), np.int8), (i, j)), (nv, nv)), directed=False)


def sprays(v, f):                                        # each leaf (or spray of leaves): centre, long axis, face, length, width
    n, lab = pieces(len(v), f); cnt = np.bincount(lab, minlength=n).astype(np.float64)
    c = np.stack([np.bincount(lab, v[:, k], n)/cnt for k in range(3)], 1); d = v-c[lab]; M = np.zeros((n, 3, 3))
    for a in range(3):
        for b in range(a, 3): M[:, a, b] = M[:, b, a] = np.bincount(lab, d[:, a]*d[:, b], n)/cnt
    w, e = np.linalg.eigh(M)
    return c.astype(np.float32), e[:, :, 2].astype(np.float32), e[:, :, 0].astype(np.float32), (np.sqrt(np.maximum(w[:, 2], 0))*3.4).astype(np.float32), (np.sqrt(np.maximum(w[:, 1], 0))*3.4).astype(np.float32), cnt


if __name__ == '__main__':
    for n in sys.argv[2:]:
        t0 = time.time(); L, B = {}, {}
        for node, mat, v, f in parts(n):
            key = node.split('_LOD')[0]
            if 'leaves' in mat:
                c, a, face, l, w, cnt = sprays(v, f); L.setdefault(key, []).append((c, a, face, l, w))
                print(n, key, mat, 'sprays', len(c), 'length', np.percentile(l, [5, 50, 95]).round(3), 'width', np.percentile(w, [5, 50, 95]).round(3), 'corners each', np.percentile(cnt, [5, 50, 95]))
            else:                                        # limbs: keep the pieces that would be seen
                m, lab = pieces(len(v), f); lo = np.full((m, 3), 9e9); hi = -lo
                for k in range(3): np.minimum.at(lo[:, k], lab, v[:, k]); np.maximum.at(hi[:, k], lab, v[:, k])
                size = np.linalg.norm(hi-lo, axis=1); B.setdefault(key, []).append((v, f, lab, size))
                print(n, key, mat, 'pieces', m, 'size', np.percentile(size, [5, 50, 95, 100]).round(2), 'triangles', len(f))
        for key in L:
            P = [np.concatenate([q[i] for q in L[key]]) for i in range(5)]; h = float(P[0][:, 1].max()); V, F, o = [], [], 0
            for v, f, lab, size in B.get(key, []):
                f = f[size[lab[f[:, 0]]] > h*.045]; u, inv = np.unique(f, return_inverse=True); V.append(v[u]); F.append(inv.reshape(-1, 3)+o); o += len(u)
            np.savez_compressed(O+key+'.npz', P=(P[0]/h).astype(np.float32), A=P[1].astype(np.float16), N=P[2].astype(np.float16), L=(P[3]/h).astype(np.float32), W=(P[4]/h).astype(np.float32),
                                V=(np.concatenate(V)/h).astype(np.float32) if V else np.zeros((0, 3), np.float32), F=np.concatenate(F).astype(np.int32) if F else np.zeros((0, 3), np.int32), h=h)
            print('  saved', key, 'height', round(h, 2), 'm,', len(P[0]), 'sprays,', sum(map(len, F)), 'limb triangles', round(time.time()-t0, 1), 's')
