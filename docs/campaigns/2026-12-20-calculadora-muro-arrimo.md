# Calculadora de empuxo no guia de muro de arrimo

**Decisão:** EXECUTE_NOW (pedido de Tiago em 20/12/2026). **Frente:** Inbound
Engine. **Alavancas:** distribuição e confiança. **Tempo até evidência:** uso
da calculadora nos primeiros 7 dias depois do vídeo.

**Tarefa do visitante.** Quem vem do vídeo "Muro de arrimo: por que um caiu e
o outro não?" informa a altura do próprio muro e compara três empurrões: seco,
com carro em cima e com água atrás.

**Hipótese.** A fala do vídeo leva à Biblioteca. A conta com as medidas da
pessoa retém mais que o exemplo fixo e aproxima do projeto estrutural quem tem
um muro para construir ou reforçar.

**Método.** Rankine, terrapleno horizontal, solo sem coesão, por metro de muro:
`Ka = tan²(45° − φ/2)`; seco `½·Ka·γ·H²`; com carro, mais `Ka·q·H`; com água,
solo com peso efetivo `γsat − γw` abaixo do nível, mais `½·γw·hw²`, com
`γw = 10 kN/m³`. O caso com água não soma a sobrecarga, como no vídeo.

| Caso (γ 18, γsat 20, φ 30°, q 10) | kN/m | 10 m de muro |
|---|---:|---:|
| 3 m, seco | 27 | 27 t |
| 3 m, com carro | 37 | 37 t |
| 3 m, água até o topo | 60 (45 água + 15 solo) | 60 t |
| 1,5 m, seco | 6,75 | 6,75 t |
| 3 m, água até 1,5 m | 35,25 (11,25 água + 24 solo) | 35,25 t |

**Fonte e dono.** Texto e campos em `scripts/site/search_gap_onda3.py`, gerados
por `publish_search_gap_guides.py`. Conta em `assets/modelos/muro-arrimo.mjs`.
Testes em `tests/muro-arrimo.test.mjs`, dentro de `npm run test:tool-compute`.

**Medição.** `tool_start` e `tool_complete` com `tool=muro-arrimo-empuxo`. As
medidas digitadas ficam no navegador e não entram nos eventos.

**Contratos.** Rota, canônica, família `editorial-library` e ponte comercial
continuam as mesmas. Sem preço, formulário de contato ou oferta nova.
ADR-STRAT-002 e ADR-STRAT-004 preservadas, sem emenda.

**Reversão.** Reverter o merge deste PR devolve o guia anterior. Não há dado
persistido nem migração. Se o vídeo já estiver no ar, a fala fica sem a
calculadora: prefira corrigir em vez de reverter.
