"""Lê o painel público GeoSIG do IGARN (RN) e grava igarn.json com o volume de cada açude.

O painel é um aplicativo Streamlit: os dados chegam por WebSocket (/_stcore/stream), e não por um endereço web comum.
Cada execução faz uma leitura, na tabela mais nova do painel. Pode rodar de novo, ou atrasada, sem estragar o arquivo:
se o painel mudar de formato ou trouxer uma tabela mais velha, nada é gravado e a execução termina com erro."""
import asyncio
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg
from websockets.asyncio.client import connect

URL = "https://geosig.igarn.rn.gov.br"
ARQ = Path(__file__).resolve().parent / "igarn.json"
MINIMO = 60  # o painel traz cerca de 70 açudes


async def mapa():
    """Abre uma sessão no painel e devolve o código do mapa, onde está o volume de cada açude."""
    async with connect(URL.replace("https", "wss") + "/_stcore/stream", subprotocols=["streamlit"], origin=URL,
                       max_size=None, open_timeout=60) as c:
        pedido = BackMsg()
        pedido.rerun_script.query_string = ""
        await c.send(pedido.SerializeToString())
        codigo = ""
        while True:
            m = ForwardMsg()
            m.ParseFromString(await asyncio.wait_for(c.recv(), 90))
            tipo = m.WhichOneof("type")
            if tipo == "delta" and m.delta.WhichOneof("type") == "new_element":
                e = m.delta.new_element
                if e.WhichOneof("type") == "component_instance" and "folium" in e.component_instance.component_name:
                    codigo = json.loads(e.component_instance.json_args)["script"]
            if tipo == "script_finished":
                return codigo


def acudes(codigo):
    dec, i, saida = json.JSONDecoder(), 0, {}
    while (i := codigo.find('"properties": {', i)) >= 0:
        p, i = dec.raw_decode(codigo, i + len('"properties": '))
        if p.get("data_rb") and p.get("Volume (m3)") is not None:
            nome = re.sub(r"\s+", " ", p["NOME_MERGE"]).strip()
            saida[nome] = {"nome": nome, "data": f"{datetime.strptime(p['data_rb'], '%d/%m/%Y'):%Y-%m-%d}",
                           "volume_m3": round(p["Volume (m3)"]), "volume_pct": round(p["Volume (%)"] or 0, 4)}
    return [saida[k] for k in sorted(saida)]


async def le():
    for vez in range(1, 4):
        try:
            return acudes(await mapa())
        except Exception as e:
            print(f"tentativa {vez}: {type(e).__name__}: {e}", file=sys.stderr)
            if vez == 3:
                raise
            await asyncio.sleep(30 * vez)


if __name__ == "__main__":
    L = asyncio.run(le())
    assert len(L) >= MINIMO, f"só {len(L)} açudes: o painel mudou, nada foi gravado"
    assert all(a["volume_m3"] >= 0 for a in L), "volume negativo, nada foi gravado"
    tabela = max(a["data"] for a in L)
    antes = json.loads(ARQ.read_text(encoding="utf-8"))["tabela"] if ARQ.exists() else ""
    assert tabela >= antes, f"tabela de {tabela}, mais velha que a gravada ({antes}); nada foi gravado"
    agora = datetime.now(timezone(timedelta(hours=-3)))
    ARQ.write_text(json.dumps({"fonte": "IGARN (RN), painel GeoSIG, " + URL, "lido_em": f"{agora:%Y-%m-%d %H:%M}", "tabela": tabela,
                               "acudes": L}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(L), "açudes, tabela de", tabela)
