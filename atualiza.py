"""Lê o painel do IGARN e envia igarn.json ao GitHub, com a hora da leitura. Pode rodar atrasado ou duas vezes no dia.
Tarefa diária do Windows: pyw -3 atualiza.py. O registro fica em atualiza.log; com falha, termina com código 1, que aparece no Agendador. A leitura tenta três vezes antes de desistir."""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

A = Path(__file__).resolve().parent
PY = str(Path(sys.executable).with_name("python.exe")) if sys.executable.lower().endswith("pythonw.exe") else sys.executable


def registra(texto):
    with open(A / "atualiza.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%d/%m/%Y %H:%M:%S}  {texto}\n")
    if sys.stdout:
        print(texto)


def roda(*c, ok=True):
    r = subprocess.run(c, cwd=A, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if ok and r.returncode:
        raise RuntimeError(f"{' '.join(map(str, c))}: {(r.stderr or r.stdout).strip()[-600:]}")
    return r


try:
    roda("git", "pull", "--rebase", "--autostash", "--quiet")
    lido = roda(PY, "-X", "utf8", "le_igarn.py").stdout.strip()
    roda("git", "add", "igarn.json")
    if roda("git", "diff", "--cached", "--quiet", ok=False).returncode:
        roda("git", "commit", "--quiet", "-m", "Leitura do painel do IGARN")
    roda("git", "push", "--quiet")
    registra(f"{lido}, enviado ao GitHub")
except Exception as e:
    registra(f"FALHOU: {e}")
    sys.exit(1)
