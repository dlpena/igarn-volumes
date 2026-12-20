"""Lê o painel do IGARN e envia igarn.json ao GitHub, com a hora da leitura. Pode rodar atrasado ou duas vezes no dia."""
import subprocess
import sys
from pathlib import Path

A = Path(__file__).resolve().parent


def roda(*c, ok=True):
    r = subprocess.run(c, cwd=A, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if ok and r.returncode:
        sys.exit(f"{' '.join(map(str, c))}\n{r.stdout}{r.stderr}")
    return r


roda("git", "pull", "--rebase", "--quiet")
print(roda(sys.executable, "le_igarn.py").stdout.strip())
roda("git", "add", "igarn.json")
if roda("git", "diff", "--cached", "--quiet", ok=False).returncode:
    roda("git", "commit", "--quiet", "-m", "Leitura do painel do IGARN")
    roda("git", "push", "--quiet")
    print("enviado ao GitHub")
