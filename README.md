# Volumes dos açudes do RN (IGARN)

Leitura diária e automática do painel público [GeoSIG do IGARN](https://geosig.igarn.rn.gov.br/), o Instituto de Gestão das Águas do Rio Grande do Norte. O painel não oferece os dados em arquivo; este repositório guarda a tabela mais nova em [`igarn.json`](igarn.json).

Os dados são do IGARN e provisórios. Este repositório não é oficial e não tem vínculo com o instituto. Para uso oficial, consulte o painel.

| Campo | O que é |
|---|---|
| `lido_em` | dia e hora da leitura, no horário de Brasília |
| `tabela` | data da tabela mais nova do painel |
| `acudes[].data` | data da medição do açude |
| `acudes[].volume_m3` | volume armazenado, em m³ |
| `acudes[].volume_pct` | volume em % da capacidade usada pelo IGARN |

A tarefa roda todo dia por volta das 6h20 (`.github/workflows/leitura.yml`) e pode atrasar. Se o painel mudar de formato, a tarefa termina com erro e o arquivo fica como estava.

Para rodar à mão: `pip install -r requirements.txt` e `python le_igarn.py`.
