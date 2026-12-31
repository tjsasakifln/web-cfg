# Editor de DWG: atender quem só quer ver o arquivo

**Decisão:** EXECUTE_NOW. Tiago decidiu em 28/12/2026 publicar sem esperar o fim da janela de 28 dias aberta em
13/12/2026, que fecha em 10/01/2027. Título, descrição e H1, objeto daquela medição, não mudam. A leitura da janela
precisa separar os dias anteriores e posteriores à publicação deste trecho.
**Frente:** Inbound Engine. **Alavanca:** distribuição. **Tempo até evidência:** 28 dias depois de o Google reler a página.

**Tarefa do visitante.** Abrir um DWG recebido e enxergar a planta, sem ter o AutoCAD e sem querer editar.

## O que se sabe

- `/cad/` está indexada, com canônica própria aceita pelo Google, liberada no robots e com o mesmo HTML para
  visitante e robô. A ferramenta abre o desenho de exemplo. Não há falha técnica.
- Nenhuma outra página do site disputa "abrir dwg online" ou "dwg online".
- A exposição em "abrir dwg online" diminuiu a partir de 05/12, com a posição ainda estável. A posição caiu por
  volta de 15 e 16/12, dentro da atualização central do Google liberada em 02/12 e concluída em 18/12
  ([painel do Google](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history)).
- No mesmo período, as buscas com "editar" e "editor" mantiveram ou ganharam posição.
- Na busca de 28/12, "abrir dwg online" traz quase só visualizadores. O texto de `/cad/` não usava "visualizar" nem
  "visualizador" para DWG.

## O que é hipótese

- O Google passou a ler "abrir dwg online" como busca de visualizador e `/cad/` como página de edição. Combina com a
  divisão entre os dois grupos de busca, mas não está provado.
- O título de 13/12 coincide com a queda de posição. Ele começa por "Abrir DWG online", o que torna improvável que
  tenha causado a perda nessa busca, mas a coincidência de datas não permite descartar.

## Mudança

Um trecho novo no corpo de `/cad/`, antes do passo a passo de edição, para quem só quer visualizar. Título, descrição,
H1, abertura e ferramenta não mudam. A data de revisão da página acompanha o texto.

**Hipótese de aquisição.** O trecho responde à intenção de visualizar e ajuda a página a voltar à primeira página de
resultados nessa busca. **Hipótese de conversão.** Quem abre a planta continua no editor; a exportação e o contato
seguem os caminhos existentes. **Dados:** `web-cfg`, sem contrato novo. **ADR afetada:** nenhuma.

**Ressalva da leitura.** O Google pré-anunciou outra atualização central para janeiro de 2027. Se ela ocorrer dentro
dos 28 dias, o resultado não pode ser atribuído só a este texto.

**Medição.** Search Console por busca, no computador, no Brasil: posição e exibições dos grupos "abrir e visualizar" e
"editar e editor". O segundo grupo é o que traz cliques e não pode perder posição. **Reversão.** Desfazer o merge.
