import json,os,sys,glob,statistics as st
M=sys.argv[1]
def run(p):
    hist=p+".jsonl"; real=p+"-realized.jsonl"
    R={(d["order_id"],d["op_id"]):d["start"] for d in map(json.loads,open(real,encoding="utf-8"))}
    cur={}; released=set(); recs={}
    for l in open(hist,encoding="utf-8"):
        d=json.loads(l)
        for a in d["changed"]:
            recs.setdefault((a["order_id"],a["op_id"]),[]).append((d["t"],a["start"],d["type"]))
    strict=[];loose=[]
    for k,s in R.items():
        rel=False; p=None; moved=None
        seq=recs.get(k,[])
        for t,ps,ty in seq:
            if t>=s: break
            if p is not None and t>=p: rel=True        # its start event passed before this change
            if rel and ty=="REPLAN": moved=ps
            p=ps
        if p is None or p<=s or not rel: continue
        # plan in force just before the start is later than the start. A record at t==s that pulls it to s first?
        same=[x for x in seq if x[0]==s]
        pulled=len(same)>1 and same[0][1]==s
        loose.append(p-s)
        if not pulled: strict.append(p-s)
    return len(R),strict,loose
groups={}
for c in ("main2-daily-load95","main2-peak-load95"):
    for pol in ("cpsat","cpsat-phantoms","cpsat-ga","cpsat-phantoms-ga","ga","ga-phantoms"):
        groups[c,pol]=[f"{M}/results-abaki/main2/experiments/results/{c}/plans/{pol}-{s}" for s in range(101,106)]
for f in glob.glob(M+"/results/**/plans/*-101.jsonl",recursive=True):
    b=os.path.basename(f)[:-6]
    if "load95" in f and ("rule" in b or "edd" in b): groups["cal "+os.path.dirname(f)[len(M)+9:-6],b]=[f[:-6]]
for g,ps in groups.items():
    n=0;A=[];per=[]
    for p in ps:
        if not os.path.exists(p+"-realized.jsonl"): continue
        k,a,_=run(p); n+=k;A+=a;per.append(len([x for x in a if x>60]))
    if n: print(f"{g[0][-28:]:28s} {g[1]:18s} runs={len(per)} ops/run={n//len(per)} early/run={len(A)/len(per):.0f} ({100*len(A)/n:.1f}%) >60min/run={sum(per)/len(per):.0f} per-run={per} median={st.median(A) if A else 0} max={max(A) if A else 0}")
