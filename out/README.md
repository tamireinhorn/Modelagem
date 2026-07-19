# GTFS não-oficial — Ramal Saracuruna–Vila Inhomirim

Feed construído de forma independente. Não é produto da SuperVia,
da TrensRJ, da AGETRANSP nem de qualquer órgão público.

## Fonte
Quadro de horários publicado pelo Governo do Estado, quando da transição entre Supervia e Trens RJ, consultado em 18/07/2026.
Geometria da via e localização das estações: OpenStreetMap,
relação 1604426, extraída em 18/07/2026 (ODbL).

## Cobertura
Dia útil (14 viagens), sábado (12) e domingo (12).
8 estações. Extensão medida: 15.818 m.

## Premissas
O quadro publica apenas horário de partida e de chegada.
Os tempos intermediários foram estimados:

1. Interpolação linear proporcional à distância acumulada
   sobre a geometria da via.
2. Tempo de parada (dwell) assumido em 30 s por estação
   intermediária, descontado do tempo total de percurso.

Origem e destino correspondem exatamente ao horário publicado.
As 6 estações intermediárias são estimativa.

## Limitações
- Feed estático: não representa atrasos, supressões ou
  alterações de grade.
- O quadro declara 46 min de percurso em todas as viagens,
  nos dois sentidos, inclusive pico. É tempo de projeto,
  não medição.
- A relação OSM contém sobreposição de ~250 m entre duas
  ways perto de Vila Inhomirim, não corrigida. Impacto máximo
  de 75 s nos tempos intermediários.
- Feriados não modelados.

## Licença
Geometria derivada do OpenStreetMap (ODbL).