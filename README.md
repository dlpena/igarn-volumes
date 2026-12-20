# Volumes dos açudes do RN (IGARN)

Leitura por programa do painel público [GeoSIG do IGARN](https://geosig.igarn.rn.gov.br/), o Instituto de Gestão das Águas do Rio Grande do Norte. O painel não oferece os dados em arquivo; este repositório guarda a tabela mais nova em [`igarn.json`](igarn.json).

Os dados são do IGARN e provisórios. Este repositório não é oficial e não tem vínculo com o instituto. Para uso oficial, consulte o painel.

| Campo | O que é |
|---|---|
| `lido_em` | dia e hora da leitura, no horário de Brasília |
| `tabela` | data da tabela mais nova do painel |
| `acudes[].data` | data da medição do açude |
| `acudes[].volume_m3` | volume armazenado, em m³ |
| `acudes[].volume_pct` | volume em % da capacidade usada pelo IGARN |

`python le_igarn.py` lê o painel e grava o arquivo; `python atualiza.py` faz isso e envia ao GitHub. Antes, `pip install -r requirements.txt`. Se o painel mudar de formato, a leitura termina com erro e o arquivo fica como estava.

A leitura não roda no GitHub Actions: em 20/12/2026, os endereços do governo do RN não responderam aos servidores dele.
