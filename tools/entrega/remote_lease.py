"""Shared NEXO lease; uses the existing authenticated GitHub session."""
import argparse, base64, hashlib, json, re, subprocess, sys, time, uuid
BRANCH = "nexo-coord-state"
PATH = "repos/byDenoso/nexo-mural/contents/coord/leases.json"

def gh(*args, data=None):
    p = subprocess.run(["gh", "api", "--hostname", "github.com", *args],
        input=None if data is None else json.dumps(data), text=True,
        capture_output=True, timeout=30)
    if p.returncode:
        raise ValueError("GitHub recusou ou não confirmou; releia o estado antes de executar.")
    return json.loads(p.stdout)

def read():
    row = gh(PATH+"?ref="+BRANCH)
    data = json.loads(base64.b64decode(row["content"]))
    if data["schema"] != 1 or not isinstance(data["leases"],dict):
        raise ValueError("Registro incompatível.")
    return row["sha"], data

def transition(doc, key, owner, action, generation, now, ttl, receipt=None):
    if not re.fullmatch(r"[0-9a-f]{64}", key) or owner not in ("LUMIA","HEDRON"):
        raise ValueError("Chave ou dono inválido.")
    if not 60 <= ttl <= 7200:
        raise ValueError("TTL deve ficar entre 60 e 7200 s.")
    rows=doc["leases"]; row=rows.get(key,{}); state=row.get("state")
    live = now < (row.get("lease_expires") or 0)
    if action=="status":
        return {**row, "effective_state": "reconcile" if state=="running" and not live
                else "expired" if state=="claimed" and not live else state}
    if action=="claim":
        if state in ("running","completed") or (state=="claimed" and live):
            raise ValueError("Chave ocupada, concluída ou com execução a conciliar.")
        row={"owner":owner,"generation":uuid.uuid4().hex,
             "state":"claimed","lease_expires":now+ttl}
    else:
        if row.get("owner")!=owner or not generation or row.get("generation")!=generation:
            raise ValueError("Lease de outro dono ou geração.")
        if action in ("recover","abandon"):
            if state!="running" or live or not (receipt or "").startswith("https://"):
                raise ValueError("Conciliação exige execução expirada e evidência com URL.")
            row.update(state="completed" if action=="recover" else "released",
                       lease_expires=None,receipt=receipt)
        elif not live or state not in ("claimed","running"):
            raise ValueError("Lease inativo.")
        elif action=="start" and state=="claimed":
            row.update(state="running",lease_expires=now+ttl)
        elif action=="renew":
            row.update(lease_expires=now+ttl)
        elif action=="release" and state=="claimed":
            row.update(state="released",lease_expires=None)
        elif action=="finish" and state=="running" and (receipt or "").startswith("https://"):
            row.update(state="completed",lease_expires=None,receipt=receipt)
        else:
            raise ValueError("Transição inválida.")
    rows[key]=row; doc["revision"]+=1
    return row

def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices="claim start finish renew release status recover abandon key".split())
    p.add_argument("values",nargs="+")
    p.add_argument("--generation")
    p.add_argument("--ttl",type=int,default=900)
    p.add_argument("--receipt")
    a=p.parse_args()
    if a.action=="key":
        if len(a.values)!=3 or not re.fullmatch(r"[0-9a-f]{64}",a.values[-1]):
            p.error("key PERGUNTA VERSAO SHA256_INSUMOS")
        print(hashlib.sha256(json.dumps(a.values,ensure_ascii=False,separators=(",",":")).encode()).hexdigest())
        return
    key,owner=a.values
    sha,doc=read()
    row=transition(doc,key,owner,a.action,a.generation,int(time.time()),a.ttl,a.receipt)
    if a.action!="status":
        expected=dict(row)
        gh("--method","PUT",PATH,"--input","-",data={
            "message":f"coord: {a.action}", "branch": BRANCH, "sha":sha,
            "content":base64.b64encode(json.dumps(doc,separators=(",",":")).encode()).decode()})
        if read()[1]["leases"].get(key)!=expected:
            raise ValueError("Estado não confirmado na releitura.")
    print(json.dumps(row))

if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,subprocess.SubprocessError,OSError) as e:
        sys.exit(str(e))
