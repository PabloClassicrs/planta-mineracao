"""Validação offline dos FBX binários do exportador Blender (Z para cima)."""
import json
import math
import struct
import sys
import zlib
from pathlib import Path
from functools import lru_cache

BASE = Path(__file__).resolve().parents[2] / "export/unreal"


def ler(path):
    path = Path(path).resolve()
    layout = json.loads(path.read_text(encoding="utf-8-sig"))
    return layout, BASE if path.name == "exemplo_layout.json" else path.parent


def velocidades(layout):
    motores = {e["id"]+"/"+p["mesh"]: p["movel"]
               for e in layout["equipamentos"] for p in e["partes"] if "movel" in p}
    links = {}
    for g in layout["engrenagens"]:
        a, b = g["motora"], g["movida"]
        x, y = g["dentes_motora"], g["dentes_movida"]
        if (a not in motores or b not in motores or b in links or
                any(type(n) is not int or n <= 0 for n in (x, y)) or
                type(g["sentido_oposto"]) is not bool or
                not math.isclose(x/y, g["relacao"], rel_tol=1e-5)):
            raise ValueError(f"Engrenagem incoerente: {g}")
        links[b] = a, (-1 if g["sentido_oposto"] else 1)*x/y

    def rpm(k, vistos):
        if k in vistos:
            raise ValueError("Ciclo nas engrenagens: "+k)
        if k in links:
            a, fator = links[k]
            return fator*rpm(a, vistos | {k})
        m = motores[k]
        return m["rpm"]*m["sentido"]

    return {k: rpm(k, set()) for k in motores}


def checar(d):
    if d["versao"] != 1 or not d["equipamentos"]:
        raise ValueError("Versão ou lista de equipamentos inválida")
    ids, perfis = set(), {}
    for e in d["equipamentos"]:
        if not e["id"] or e["id"] in ids or not e["partes"] or not e["fbx"]:
            raise ValueError("Equipamento vazio ou repetido: "+e["id"])
        ids.add(e["id"])
        nomes = set()
        vetores = [e["location"], e["rotation"]]
        for p in e["partes"]:
            n, c = p["mesh"], p["colisao"]
            if n in nomes or c not in ("complexa","simples","nenhuma") or perfis.setdefault(n,c) != c:
                raise ValueError("Parte repetida ou colisão inválida: "+n)
            nomes.add(n)
            if "movel" in p:
                m = p["movel"]
                vetores.extend([m["pivo_local"], m["eixo_local"]])
                if (not math.isclose(math.hypot(*m["eixo_local"]), 1, abs_tol=.0001)
                        or m["sentido"] not in (-1,1) or not math.isfinite(m["rpm"])
                        or m["rpm"] < 0 or m["origem_na_malha"] not in ("auto","zero","pivo")):
                    raise ValueError("Movimento inválido: "+n)
        if any(len(v)!=3 or not all(map(math.isfinite,v)) for v in vetores):
            raise ValueError("Vetor inválido: "+e["id"])
    return velocidades(d)


def nodes(f, wide, end):
    """Lê apenas os registros necessários. Ignora índices, UVs, normais etc."""
    def unpack(fmt):
        return struct.unpack("<"+fmt, f.read(struct.calcsize("<"+fmt)))

    def prop():
        t = f.read(1).decode()
        if t == "S":
            return f.read(unpack("I")[0]).split(b"\0")[0].decode()
        if t == "d":
            count, compressed, size = unpack("III")
            raw = f.read(size)
            return zlib.decompress(raw) if compressed else raw
        return unpack({"C":"?", "Y":"h", "I":"i", "L":"q", "F":"f", "D":"d"}[t])[0]

    while f.tell() < end:
        stop, count, size, length = unpack("QQQB" if wide else "IIIB")
        if not stop:
            break
        key = f.read(length).decode()
        if key in ("Objects","Connections","Model","Geometry","Properties70","GlobalSettings"):
            args = [prop() for _ in range(count)]
            yield key, args, list(nodes(f, wide, stop))
        elif key in ("Vertices","P","C"):
            yield key, [prop() for _ in range(count)], []
        f.seek(stop)


@lru_cache(None)
def caixas(path):
    with path.open("rb") as f:
        if not f.read(23).startswith(b"Kaydara FBX Binary"):
            raise ValueError(f"FBX não binário: {path}")
        wide = struct.unpack("<I", f.read(4))[0] >= 7500
        tree = {k:c for k,a,c in nodes(f,wide,path.stat().st_size)}

    def props(children):
        return {v[0]:v[4:] for k,a,c in children if k=="Properties70" for _,v,_ in c}

    settings = props(tree["GlobalSettings"])
    models, geo = {}, {}
    parents = {a[1]:a[2] for k,a,c in tree["Connections"] if a[0]=="OO"}
    for k,a,c in tree["Objects"]:
        if k=="Model":
            models[a[0]] = a[1], props(c)
        elif k=="Geometry" and a[2]=="Mesh":
            raw = next(v[0] for name,v,_ in c if name=="Vertices")
            geo[a[0]] = raw

    def produto(a,b):
        return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]

    def transform(i):
        if not i:
            return [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
        _, p = models[i]
        x,y,z = map(math.radians,p.get("Lcl Rotation",[0]*3))
        from math import cos as c, sin as s
        rz = [[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]]
        ry = [[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]
        rx = [[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]
        scale = p.get("Lcl Scaling",[1]*3)
        trs = [[v*k for v,k in zip(row,scale)]+[t] for row,t in
               zip(produto(produto(rz,ry),rx),p.get("Lcl Translation",[0]*3))]
        return produto(transform(parents.get(i)),trs+[[0,0,0,1]])

    result = {}
    for i,raw in geo.items():
        j = parents[i]
        mat = transform(j)
        sign = settings["CoordAxisSign"][0]
        axes = [(0,sign),(1,-sign),(2,1)] if settings["UpAxis"][0]==2 else [(0,sign),(2,1),(1,1)]
        lo,hi = [],[]
        for axis,direction in axes:
            a,b,c,t = [v*direction*settings["UnitScaleFactor"][0] for v in mat[axis]]
            low, high = math.inf, -math.inf
            for x,y,z in struct.iter_unpack("<ddd",raw):
                v = a*x+b*y+c*z+t
                if v < low:
                    low = v
                if v > high:
                    high = v
            lo.append(low)
            hi.append(high)
        result[models[j][0]] = lo,hi
    return result


def validar(path):
    d, base = ler(path)
    checar(d)
    erros = []
    for e in d["equipamentos"]:
        bounds = {}
        for file in e["fbx"]:
            if not (base/file).is_file():
                print("AVISO: falta",file)
            else:
                bounds.update(caixas(base/file))
        for p in e["partes"]:
            n = p["mesh"]
            if n not in bounds:
                if all((base/f).exists() for f in e["fbx"]):
                    erros.append(e["id"]+": ausente "+n)
            elif "movel" in p:
                lo,hi = bounds[n]
                v = p["movel"]["pivo_local"]
                if any(not a-.1 <= x <= b+.1 for a,x,b in zip(lo,v,hi)):
                    erros.append(f"{n}: pivô {v} fora de {lo} a {hi}")
    if erros:
        raise ValueError("\n".join(erros))
    print(f"OK: {len(d['equipamentos'])} equipamentos, {caixas.cache_info().currsize} FBX")


if __name__ == "__main__":
    validar(sys.argv[1] if len(sys.argv)>1 else BASE/"layout.json")


