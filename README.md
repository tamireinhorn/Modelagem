# GTFS não-oficial — Trens urbanos da Região Metropolitana do Rio de Janeiro

## Disclaimer
Estes dados não são oficiais de qualquer órgão público do estado do Rio de Janeiro, da Trens RJ, da Supervia, AGETRANSP ou qualquer outro ente ou empresa. Os dados usados são públicos, mas a metodologia é minha, e os erros também. Estes dados não devem ser tomados como verdade absoluta, nem devem ser usados para planejamento diário de deslocamento dos passageiros.
Foram modelados todos os ramais atualmente disponíveis, bem como todas as viagens no quadro de horários mencionado anteriormente.

## Motivação

A ausência de publicação de GTFS oficial das linhas metroferroviárias da Região Metropolitana do Rio de Janeiro (RMRJ) impossibilita o uso de modelos sofisticados de estimação de demanda reprimida, acessibilidade, etc.
Como os trens urbanos do Rio de Janeiro se encontram, neste momento, com demanda relativamente baixa e em plena operação comercial por uma nova permissionária, decidi começar por eles, buscando maneiras de conversão do quadro de horários e dos trajetos publicamente disponíveis em uma estimativa de GTFS, facilitando a pesquisa e as discussões sobre mobilidade que devem tomar forma durante o ciclo eleitoral.




## Fonte
Quadro de horários publicado pelo Governo do Estado, quando da transição entre Supervia e Trens RJ, consultado em 18/07/2026, no [link](/www.rj.gov.br/casacivil/node/1069).
As geometrias das vias e localização das estações foram obtidas via Overpass Turbo, que realiza queries com dados do OpenStreet Map.

## Premissas
O quadro publica apenas horário de partida e de chegada.
As chegadas nas estações intermediárias foram estimados mediante:
1. Interpolação linear proporcional à distância acumulada sobre a geometria da via.
2. Tempo de parada (dwell) assumido em 30s por estação
   intermediária, descontado do tempo total de percurso.


Caso o serviço seja expresso, a lista de paradas foi obtida mediante consulta aos sites da Trens RJ e Supervia, e demais fontes de informação. Saliente-se que a lista de paradas dos expressos não é sempre bem definida em página clara.

## Limitações
- A relação OSM contém sobreposição de ~250 m entre duas
  ways perto de Vila Inhomirim, não corrigida. Impacto máximo
  de 75 s nos tempos intermediários.
- Feriados não modelados, assume-se a grade de domingo ou sábado.
- A grade horária parece ter sido atualizada pela TrensRJ, mas não foi disponibilizada ao público. Portanto, pode existir alguma defasagem.
- A interpolação linear para estimar a distância entre estações irá errar em trechos menos densos, gerando um descasamento da ordem de dezenas de segundos até 1 minuto nos tempos estimados de chegada.


## Como usar
Os arquivos .txt necessários já estão no repositório, na pasta `out` e se manterão atualizados tanto quanto possível. Para gerar os arquivos dinâmicos, como `trips.txt, stop_times.txt` basta rodar o processo `geojson_extractor_stops.py`. O ambiente usado para o código foi feito via uv. 

## Licença
Geometria derivada do OpenStreetMap (ODbL).