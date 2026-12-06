"""PolyBrutus Infinity V0.1 — symbolic prism laboratory."""
import argparse, json, math, time, itertools
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODES = ("hyperprism", "orthogonal")
def seed(n, kind, height="2", custom=None):
    h=Q(height)
    if h<=0 or n<3: raise ValueError("N >= 3 and height > 0")
    if kind=="regular":
        return dict(n=n,kind=kind,h=h,mean_norm=Q(1)+h*h/4,coords=None)
    raw=[tuple(map(Q,p)) for p in custom] if custom else [(Q(i),Q(i*i)) for i in range(n)]
    if len(raw)!=n or any(len(p)!=2 for p in raw) or len(set(raw))!=n: raise ValueError("Invalid vertices")
    # Strict convexity: all other points lie strictly on one side of each directed edge.
    signs=set()
    for i,a in enumerate(raw):
        b=raw[(i+1)%n]
        for j,c in enumerate(raw):
            if j in (i,(i+1)%n): continue
            cross=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if not cross: raise ValueError("Collinear vertices")
            signs.add(cross>0)
    if len(signs)!=1: raise ValueError("Use strictly convex vertices in boundary order")
    cx=sum(x for x,y in raw)/n; cy=sum(y for x,y in raw)/n
    xy=[(x-cx,y-cy) for x,y in raw]
    mean=sum(x*x+y*y for x,y in xy)/n+h*h/4
    return dict(n=n,kind=kind,h=h,mean_norm=mean,coords=xy)

def metrics(s,d,mode):
    if not 3<=d<=1000: raise ValueError("3 <= D <= 1000")
    if mode not in MODES: raise ValueError("Unknown mode")
    m=2*s["n"]; k=d-3; a=s["mean_norm"]; h=s["h"]
    if mode=="hyperprism":
        v=m*(1<<k)
        total=v*v*(a+k*h*h/4)
        rule="base_distance_sq + h^2 * Hamming(binary extrusion labels)"
    else:
        v=m+k
        total=v*(m*a+k)-k
        rule="seed distances; seed-to-axis = seed_norm_sq+1; distinct axes = 2"
    return dict(mode=mode,base=s["kind"],sides=s["n"],dimension=d,
                affine_rank=d,vertices=v,pairs=v*(v-1)//2,
                sum_squared_distances=str(total),distance_rule=rule)

def descriptor(s):
    return dict(n=s["n"],kind=s["kind"],height=str(s["h"]),
        base_distance_rule="2-2*cos(2*pi*(i-j)/N)" if s["coords"] is None else "squared Euclidean distance of centered rational coordinates",
        centered_base=None if s["coords"] is None else [[str(x),str(y)] for x,y in s["coords"]],
        regular_radius=1 if s["coords"] is None else None,
        seed="base x {-h/2,+h/2}",extension_axis_norm=1)

def generate(s,mode,target,path):
    with path.open("w",encoding="utf-8") as f:
        f.write(json.dumps({"schema":"polybrutus-infinity-v0.1","seed":descriptor(s)})+"\n")
        for d in range(3,target+1):
            f.write(json.dumps(metrics(s,d,mode))+"\n")
    return target-2

def explicit(s,d,mode):
    n=s["n"]; h=s["h"]; k=d-3
    xy=s["coords"] or [(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)]
    seedpts=[tuple(p)+(z,) for p in xy for z in (-h/2,h/2)]
    if mode=="hyperprism":
        return [p+bits for p in seedpts for bits in itertools.product((-h/2,h/2),repeat=k)]
    return [p+(0,)*k for p in seedpts]+[(0,)*3+tuple(int(i==j) for i in range(k)) for j in range(k)]

def selftest():
    count=0
    for n in range(3,8):
        for kind in ("regular","irregular"):
            s=seed(n,kind)
            for mode in MODES:
                for d in (3,4,5):
                    pts=explicit(s,d,mode); r=metrics(s,d,mode)
                    total=sum(sum((x-y)**2 for x,y in zip(a,b)) for a,b in itertools.combinations(pts,2))
                    assert len(pts)==r["vertices"] and len(pts)*(len(pts)-1)//2==r["pairs"]
                    expected=Q(r["sum_squared_distances"])
                    if kind=="regular": assert math.isclose(float(total),float(expected),rel_tol=1e-12)
                    else: assert total==expected
                    count+=1
                r=metrics(s,1000,mode)
                assert r["affine_rank"]==1000 and r["pairs"]==r["vertices"]*(r["vertices"]-1)//2
    return count

def gui():
    import tkinter as tk
    from tkinter import ttk,messagebox
    root=tk.Tk(); root.title("PolyBrutus Infinity | D1000"); root.geometry("790x580")
    n=tk.StringVar(value="7"); kind=tk.StringVar(value="regular"); mode=tk.StringVar(value="hyperprism")
    h=tk.StringVar(value="2"); target=tk.StringVar(value="1000"); status=tk.StringVar(value="Ready")
    frame=ttk.Frame(root,padding=12); frame.pack(fill="both",expand=True)
    for i,(label,var,choices) in enumerate([("Sides",n,None),("Base",kind,("regular","irregular")),("Mode",mode,MODES),("Height",h,None),("Target D",target,None)]):
        ttk.Label(frame,text=label).grid(row=0,column=i,sticky="w")
        w=ttk.Combobox(frame,textvariable=var,values=choices,state="readonly",width=13) if choices else ttk.Entry(frame,textvariable=var,width=12)
        w.grid(row=1,column=i,padx=3)
    out=tk.Text(frame,height=20,wrap="word"); out.grid(row=4,column=0,columnspan=5,sticky="nsew")
    frame.rowconfigure(4,weight=1)
    for i in range(5): frame.columnconfigure(i,weight=1)
    progress=ttk.Progressbar(frame,maximum=1000); progress.grid(row=3,column=0,columnspan=5,sticky="ew",pady=8)
    ttk.Label(frame,textvariable=status).grid(row=5,column=0,columnspan=5,sticky="w")
    state={"auto":False,"d":2,"seed":None,"mode":None,"path":None,"target":None}
    def log(s):
        out.insert("end",s+"\n"); out.see("end")
    def reset():
        state.update(auto=False,d=2,seed=None,mode=None,path=None,target=None)
        progress["value"]=0; status.set("Ready — new run"); log("New run; previous journal preserved.")
    def nextrow():
        try:
            if state["seed"] is None:
                t=int(target.get())
                if not 3<=t<=1000: raise ValueError("Target must be 3..1000")
                s=seed(int(n.get()),kind.get(),h.get())
                folder=ROOT/"results"; folder.mkdir(exist_ok=True)
                path=folder/("run_"+str(time.time_ns())+".jsonl")
                with path.open("x",encoding="utf-8") as f: f.write(json.dumps({"seed":descriptor(s)})+"\n")
                state.update(seed=s,mode=mode.get(),path=path,target=t)
                log(str(path))
            if state["d"]>=state["target"]: state["auto"]=False; return
            d=state["d"]+1; r=metrics(state["seed"],d,state["mode"])
            with state["path"].open("a",encoding="utf-8") as f: f.write(json.dumps(r)+"\n")
            state["d"]=d; progress["value"]=d
            status.set(f"D{d}/{state['target']} | {state['mode']}")
            if d==3 or d%25==0 or d==state["target"] or not state["auto"]:
                v=str(r["vertices"]); log(f"D{d} | vertices: {v if len(v)<45 else v[:18]+'... ('+str(len(v))+' digits)'}")
            if d==state["target"]: state["auto"]=False; log("COMPLETE — symbolic journal saved.")
        except Exception as e:
            state["auto"]=False; messagebox.showerror("Error",str(e))
    def tick():
        if not state["auto"]: return
        for _ in range(20):
            if not state["auto"]: break
            nextrow()
        if state["auto"]: root.after(10,tick)
    def auto():
        if not state["auto"]: state["auto"]=True; tick()
    def stop(): state["auto"]=False; status.set(f"Stopped at D{state['d']}")
    for i,(label,fn) in enumerate([("NEXT",nextrow),("AUTO NEXT",auto),("STOP",stop),("NEW RUN",reset)]):
        ttk.Button(frame,text=label,command=fn).grid(row=2,column=i,pady=6)
    log("Choose parameters before NEXT. NEW RUN applies changed parameters. No dense D1000 matrices.")
    root.mainloop()

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--test",action="store_true"); a.add_argument("--batch",action="store_true")
    a.add_argument("--sides",type=int,default=7); a.add_argument("--base",choices=("regular","irregular"),default="regular")
    a.add_argument("--mode",choices=MODES,default="hyperprism"); a.add_argument("--height",default="2")
    a.add_argument("--target",type=int,default=1000); a.add_argument("--output"); a.add_argument("--vertices-json")
    args=a.parse_args()
    if args.test: print("PASS:",selftest(),"small explicit comparisons; 20 D1000 symbolic checks")
    elif args.batch:
        if not 3<=args.target<=1000: a.error("Target must be 3..1000")
        custom=json.loads(Path(args.vertices_json).read_text()) if args.vertices_json else None
        if custom is not None and args.base!="irregular": a.error("Custom vertices require irregular base")
        s=seed(args.sides,args.base,args.height,custom)
        folder=ROOT/"results"; folder.mkdir(exist_ok=True)
        path=Path(args.output) if args.output else folder/("run_"+str(time.time_ns())+".jsonl")
        if path.exists(): raise FileExistsError(path)
        print("Rows:",generate(s,args.mode,args.target,path),"File:",path)
    else: gui()
