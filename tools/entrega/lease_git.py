#!/usr/bin/env python3
"""Trava compartilhada via git (para sessoes cujo proxy recusa PUT em contents).

Mesma maquina de estados e mesma chave de remote_lease.py (importa `transition`);
so muda o transporte: clone da branch nexo-coord-state, commit e `git push` SEM force.
Push recusado (nao fast-forward) equivale ao 409: nada foi gravado, releia e decida.
Uso identico: lease_git.py key|claim|start|renew|finish|release|status|recover|abandon ...
Diretorio de trabalho: $NEXO_COORD_DIR (padrao ~/.cache/nexo-coord). Nunca grava credenciais.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_lease as R

REMOTE = os.environ.get("NEXO_COORD_REMOTE", "https://github.com/byDenoso/nexo-mural.git")
DIR = Path(os.environ.get("NEXO_COORD_DIR", Path.home() / ".cache" / "nexo-coord"))
FILE = "coord/leases.json"


def git(*a, check=True):
    p = subprocess.run(["git", "-C", str(DIR), *a], capture_output=True, text=True, timeout=60)
    if check and p.returncode:
        raise ValueError("git recusou: " + p.stderr.strip()[:200])
    return p


def sync():
    if not (DIR / ".git").is_dir():
        DIR.parent.mkdir(parents=True, exist_ok=True)
        p = subprocess.run(["git", "clone", "-q", "--branch", R.BRANCH, "--single-branch", REMOTE, str(DIR)],
                           capture_output=True, text=True, timeout=120)
        if p.returncode:
            raise ValueError("clone falhou: " + p.stderr.strip()[:200])
    git("fetch", "-q", "origin", R.BRANCH)
    git("reset", "-q", "--hard", f"origin/{R.BRANCH}")
    doc = json.loads((DIR / FILE).read_text())
    if doc.get("schema") != 1 or not isinstance(doc.get("leases"), dict):
        raise ValueError("Registro incompativel.")
    return doc


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices="claim start finish renew release status recover abandon key".split())
    p.add_argument("values", nargs="+")
    p.add_argument("--generation")
    p.add_argument("--ttl", type=int, default=900)
    p.add_argument("--receipt")
    a = p.parse_args()
    if a.action == "key":
        sys.argv = [sys.argv[0], "key", *a.values]
        return R.main()
    key, owner = a.values
    for tentativa in (1, 2):
        doc = sync()
        row = R.transition(doc, key, owner, a.action, a.generation, int(time.time()), a.ttl, a.receipt)  # revalida a cada tentativa
        if a.action == "status":
            break
        expected = dict(row)
        (DIR / FILE).write_text(json.dumps(doc, separators=(",", ":")))
        git("-c", "user.name=nexo-coord", "-c", "user.email=coord@nexo.invalid", "commit", "-q", "-am", f"coord: {a.action}")
        push = git("push", "-q", "origin", f"HEAD:{R.BRANCH}", check=False)
        if push.returncode == 0:
            if sync()["leases"].get(key) != expected:
                raise ValueError("Estado nao confirmado na releitura.")
            break
        # So o claim repete (e revalida contra o estado novo); os demais param e mandam reler.
        if a.action != "claim" or tentativa == 2:
            raise ValueError("push recusado (outro escritor ou sem permissao); nada confirmado, releia antes de executar: "
                             + push.stderr.strip()[:160])
    print(json.dumps(row))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, subprocess.SubprocessError, OSError) as e:
        sys.exit(str(e))
