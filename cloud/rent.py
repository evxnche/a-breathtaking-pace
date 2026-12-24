"""Rents one graphics card machine on Google Cloud for this film. Only ever touches the machine it made itself."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error
P=os.environ["GCP_PROJECT"]; NAME="film-pace"; HERE=os.path.dirname(os.path.abspath(__file__)); _t=[None,0]
def token():
    if _t[0] and time.time()<_t[1]: return _t[0]
    c=json.load(open(os.path.join(os.environ["APPDATA"],"gcloud","application_default_credentials.json")))
    r=json.load(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token",data=urllib.parse.urlencode(dict(client_id=c["client_id"],client_secret=c["client_secret"],refresh_token=c["refresh_token"],grant_type="refresh_token")).encode()),timeout=30))
    _t[0]=r["access_token"]; _t[1]=time.time()+3000; return _t[0]
def call(m,u,b=None):
    r=urllib.request.Request("https://compute.googleapis.com/compute/v1/projects/"+P+u,method=m,data=json.dumps(b).encode() if b else None,headers={"Authorization":"Bearer "+token(),"Content-Type":"application/json","x-goog-user-project":P})
    try: return json.load(urllib.request.urlopen(r,timeout=60))
    except urllib.error.HTTPError as e:
        t=e.read().decode() or "{}"
        try: return {"error":json.loads(t).get("error",{}),"code":e.code}
        except Exception: return {"error":t[:200],"code":e.code}
    except Exception as e: return {"error":str(e)}
def wait(op,z):
    for _ in range(120):
        o=call("GET",f"/zones/{z}/operations/{op}")
        if o.get("status")=="DONE": return o
        time.sleep(2)
    return {"error":"still waiting"}
def make(z,machine,model,hours=10):
    key=open(os.path.join(HERE,"key.pub")).read().strip()
    s=dict(onHostMaintenance="TERMINATE",automaticRestart=False,maxRunDuration=dict(seconds=str(hours*3600)),instanceTerminationAction="DELETE")
    if model!="STANDARD": s["provisioningModel"]=model
    if model=="FLEX_START": s["requestValidForDuration"]=dict(seconds="90")
    disk="hyperdisk-balanced" if machine.startswith("g4") else "pd-balanced"
    b=dict(name=NAME,machineType=f"zones/{z}/machineTypes/{machine}",labels={"purpose":"film-render","owner":"claude"},
      disks=[dict(boot=True,autoDelete=True,initializeParams=dict(sourceImage="projects/deeplearning-platform-release/global/images/family/pytorch-2-9-cu129-ubuntu-2404-nvidia-580",diskSizeGb="160",diskType=f"zones/{z}/diskTypes/{disk}"))],
      networkInterfaces=[dict(network="global/networks/default",accessConfigs=[dict(name="External NAT",type="ONE_TO_ONE_NAT")])],scheduling=s,reservationAffinity=dict(consumeReservationType="NO_RESERVATION"),
      metadata=dict(items=[dict(key="ssh-keys",value="film:"+key),dict(key="install-nvidia-driver",value="True")]))
    r=call("POST",f"/zones/{z}/instances",b)
    if "error" in r: return False,str(r["error"].get("message",r["error"]) if isinstance(r["error"],dict) else r["error"])[:150]
    o=wait(r["name"],z)
    if "error" in o: return False,json.dumps(o["error"])[:150]
    json.dump(dict(zone=z,machine=machine,model=model),open(os.path.join(HERE,"where.json"),"w")); return True,"ok"
def zones(machine):
    out=[]; tok=""
    while True:
        r=call("GET",f"/aggregated/machineTypes?filter=name%3D{machine}&maxResults=500"+("&pageToken="+tok if tok else ""))
        for z,v in r.get("items",{}).items():
            if v.get("machineTypes"): out.append(z.split("/")[-1])
        tok=r.get("nextPageToken","")
        if not tok: break
    o=lambda z:(-1 if z=="us-east4-c" else 0 if z.startswith("us-") else 1 if z.startswith("europe-west4") else 2 if z.startswith("europe") else 3 if z.startswith("northamerica") else 9)
    return [z for z in sorted(out,key=lambda z:(o(z),z)) if o(z)<9 and not z.startswith("europe-west2")]
def where(): return json.load(open(os.path.join(HERE,"where.json")))["zone"]
def ip():
    i=call("GET",f"/zones/{where()}/instances/{NAME}"); return i["networkInterfaces"][0]["accessConfigs"][0].get("natIP"),i["status"],i.get("scheduling",{}).get("terminationTime")
if __name__=="__main__":
    a=sys.argv[1]
    if a=="hunt":
        end=time.time()+float(sys.argv[2])*60; plan=[("g2-standard-16","STANDARD"),("g2-standard-12","STANDARD"),("g2-standard-8","STANDARD"),("g2-standard-8","FLEX_START")]
        zs={m:zones(m) for m in {p[0] for p in plan}}; print({k:len(v) for k,v in zs.items()},flush=True); why={}
        while time.time()<end:
            for m,mod in plan:
                for z in zs[m]:
                    ok,msg=make(z,m,mod)
                    if ok:
                        time.sleep(45)
                        try: st=ip()
                        except Exception: st=("","GONE",None)
                        print("GOT",m,mod,z,*st,flush=True)
                        if st[1]=="RUNNING": sys.exit()
                        print("taken back by google within a minute, still looking",flush=True); time.sleep(20); continue
                    k=(m,mod,"stock" if "EXHAUST" in msg or "enough resources" in msg else "quota" if "uota" in msg else msg[:90]); why[k]=why.get(k,0)+1
                    time.sleep(1 if k[2]!="quota" else 6)
                print(time.strftime("%T"),m,mod,{k[2]:v for k,v in why.items() if k[:2]==(m,mod)},flush=True)
        print("NONE")
    if a=="ip": print(*ip())
    if a=="list":
        for z,v in call("GET","/aggregated/instances").get("items",{}).items():
            for i in v.get("instances",[]): print(i["name"],z,i["status"],i["machineType"].split("/")[-1])
        print("(end of list)")
    if a=="delete": r=call("DELETE",f"/zones/{where()}/instances/{NAME}"); print(r.get("status"),r.get("error","")); print(wait(r["name"],where()).get("status"))
