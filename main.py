import os
# Packed-int Dijkstra grouped by source.
# Parse: whitespace->comma translate (C) + _json C scanner (cheap
# import, unlike json). Edge packed (w<<15)|v (N<=25000<32768);
# heap key (dist<<15)|node. Early stop when all targets of a source
# settle; dist reset only for touched nodes. Bidirectional per query
# when sources are mostly distinct; weak-component DSU skip when
# there are many distinct sources (fragmented graphs).
TAB=bytes(44 if i in (9,10,13,32) else i for i in range(256))

class _Ctx:
    object_hook=None; parse_int=int; parse_float=float
    parse_constant=lambda x:None; strict=True
    object_pairs_hook=None; memo={}

def parse_nums(data):
    try:
        from _json import make_scanner
        scan=make_scanner(_Ctx())
        return scan('['+data.strip().translate(TAB).decode()+']',0)[0]
    except Exception:
        return list(map(int,data.split()))

def dijkstra(adj,s,targets,ans,idxs,dist,touched,push,pop):
    need=len(targets); single=targets.pop() if need==1 else -1
    dist[s]=0; touched.append(s); heap=[s]
    while heap:
        key=pop(heap); u=key&32767; d=key>>15
        if d!=dist[u]: continue
        if need==1:
            if u==single: break
        elif u in targets:
            targets.discard(u); need-=1
            if need==0: break
        for e in adj[u]:
            v=e&32767; nd=d+(e>>15)
            dv=dist[v]
            if dv==-1 or nd<dv:
                if dv==-1: touched.append(v)
                dist[v]=nd; push(heap,(nd<<15)|v)
    for t,i in idxs: ans[i]=dist[t]
    for v in touched: dist[v]=-1
    touched.clear()

def bidir(adj,radj,s,t,distf,distb,tf,tb,push,pop):
    if s==t: return 0
    distf[s]=0; tf.append(s); distb[t]=0; tb.append(t)
    hf=[s]; hb=[t]; mu=None
    while hf and hb:
        topf=hf[0]>>15; topb=hb[0]>>15
        if mu is not None and topf+topb>=mu: break
        if topf<=topb:
            key=pop(hf); u=key&32767; d=key>>15
            if d!=distf[u]: continue
            if distb[u]!=-1:
                cand=d+distb[u]
                if mu is None or cand<mu: mu=cand
            for e in adj[u]:
                v=e&32767; nd=d+(e>>15); dv=distf[v]
                if dv==-1 or nd<dv:
                    if dv==-1: tf.append(v)
                    distf[v]=nd; push(hf,(nd<<15)|v)
                    if distb[v]!=-1:
                        cand=nd+distb[v]
                        if mu is None or cand<mu: mu=cand
        else:
            key=pop(hb); u=key&32767; d=key>>15
            if d!=distb[u]: continue
            if distf[u]!=-1:
                cand=d+distf[u]
                if mu is None or cand<mu: mu=cand
            for e in radj[u]:
                v=e&32767; nd=d+(e>>15); dv=distb[v]
                if dv==-1 or nd<dv:
                    if dv==-1: tb.append(v)
                    distb[v]=nd; push(hb,(nd<<15)|v)
                    if distf[v]!=-1:
                        cand=nd+distf[v]
                        if mu is None or cand<mu: mu=cand
    for v in tf: distf[v]=-1
    for v in tb: distb[v]=-1
    tf.clear(); tb.clear()
    return -1 if mu is None else mu

def solve(data):
    if not data.strip(): return ''
    nums=parse_nums(data)
    n,m,q=nums[0],nums[1],nums[2]
    end=3+3*m
    ans=[-1]*q
    if q==0: return ''
    if m==0:
        for qi in range(q):
            if nums[end+2*qi]==nums[end+2*qi+1]: ans[qi]=0
        return '\n'.join(map(str,ans))+'\n'
    from heapq import heappush as push,heappop as pop
    qs=nums[end:end+2*q:2]
    distinct=len(set(qs))
    use_bidir = distinct>=max(8,q*3//4) and m>4000 and distinct<=400
    use_dsu = distinct>400
    adj=[[] for _ in range(n)]
    radj=[[] for _ in range(n)] if use_bidir else None
    parent=list(range(n)) if use_dsu else None
    i=3
    if parent is not None:
        while i<end:
            u=nums[i]; v=nums[i+1]
            adj[u].append((nums[i+2]<<15)|v); i+=3
            ru=u
            while parent[ru]!=ru:
                parent[ru]=parent[parent[ru]]; ru=parent[ru]
            rv=v
            while parent[rv]!=rv:
                parent[rv]=parent[parent[rv]]; rv=parent[rv]
            if ru!=rv: parent[ru]=rv
    elif radj is not None:
        while i<end:
            u=nums[i]; v=nums[i+1]; w=nums[i+2]; i+=3
            adj[u].append((w<<15)|v); radj[v].append((w<<15)|u)
    else:
        while i<end:
            adj[nums[i]].append((nums[i+2]<<15)|nums[i+1]); i+=3
    dist=[-1]*n; touched=[]
    if use_bidir:
        distb=[-1]*n; tb=[]; cache={}
        for qi in range(q):
            s=nums[end+2*qi]; t=nums[end+2*qi+1]
            key=(s,t); r=cache.get(key)
            if r is None:
                r=bidir(adj,radj,s,t,dist,distb,touched,tb,push,pop)
                cache[key]=r
            ans[qi]=r
    else:
        groups={}
        for qi in range(q):
            s=nums[end+2*qi]; t=nums[end+2*qi+1]
            if s==t:
                ans[qi]=0; continue
            if parent is not None:
                rs=s
                while parent[rs]!=rs:
                    parent[rs]=parent[parent[rs]]; rs=parent[rs]
                rt=t
                while parent[rt]!=rt:
                    parent[rt]=parent[parent[rt]]; rt=parent[rt]
                if rs!=rt: continue  # different weak components: -1
            g=groups.get(s)
            if g is None: groups[s]=[(t,qi)]
            else: g.append((t,qi))
        for s,idxs in groups.items():
            targets=set(t for t,_ in idxs)
            dijkstra(adj,s,targets,ans,idxs,dist,touched,push,pop)
    return '\n'.join(map(str,ans))+'\n'

def main():
    inp=os.environ.get('MAKEFUN_INPUT_DIR','/input')
    out=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
    name=None
    try:
        for fn in os.listdir(inp):
            if fn.endswith('.in'): name=fn; break
    except OSError:
        pass
    if name is None:
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read())); return
    with open(os.path.join(inp,name),'rb') as f: data=f.read()
    dest=os.path.join(out,name[:-3]+'.out')
    with open(dest,'w') as f: f.write(solve(data))

if __name__=='__main__':
    main()
