# Publicação conjunta de 29/12/2026

Decisão do fundador em 29/12/2026: juntar os PRs prontos em um só, para publicar tudo de uma vez.
Cada merge no `main` durante uma publicação invalidava a que estava em curso. Estado: EXECUTE_NOW, frente Inbound Engine.

| PR | Entrega |
| --- | --- |
| #1047 | Compra online do laudo de avaliação, projetos a partir de 5 dias e aviso de compra paga |
| #1052 | Preço de R$ 990 do diagnóstico com protótipo |
| #1055 | Gerador de ETP nas buscas por geração online, com modelo preenchido |
| #1054 | Gerador de ETP: revisão e emissão sem travar o usuário |
| #1056 | Editor DWG: nome do arquivo visível entre 1.024 e 1.239 px |
| #1006 | Conteúdo principal das ferramentas e de `/entregas/` no primeiro quadro pintado |
| #1053 | Publicação aprovada segue mesmo quando outro merge entra no `main` |
| #1043 | Nota baixa isolada do Lighthouse confirmada pela mediana de três medições |
| #1003 | Testes POS-INB-07 atualizados às páginas atuais |

Fora desta publicação: #1040, por causa da janela de medição que fecha em 12/01/2027, e as atualizações de dependências.

**Reversão:** cada PR entra como um merge próprio e pode ser desfeito com `git revert -m 1`, seguido da
regeneração dos hashes, do mapa de decisão e da primeira dobra.
