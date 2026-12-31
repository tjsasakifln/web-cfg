# Como publicar uma prova real de cliente

Bastam três coisas (decisão do fundador, 31/12/2026):

1. **Autorização escrita** do cliente. E-mail ou mensagem com o texto aprovado serve; [autorizacao.md](autorizacao.md) é um modelo.
2. **Escopo autorizado**: o que pode aparecer e se o nome entra ou não.
3. **Forma de retirar**: como o cliente pede a saída.

Guarde a autorização fora deste repositório, que é público. Nome, contato e documento do cliente nunca entram no registro.

## No repositório

Acrescente um item em `records`, em `data/site/permissioned-proof-registry.json`:

```json
{
  "proof_id": "laudo-inventario-2027",
  "public_url": "https://confenge.com.br/avaliacao-imoveis-urbanos/",
  "permission_class": "redacted",
  "public_fields": ["comment"],
  "authorization": { "written": true, "obtained_at": "2027-01-10", "private_ref": "private://provas/laudo-inventario-2027" },
  "withdrawal": { "how": "Pedido por escrito; sai na publicação seguinte." },
  "withdrawn_at": null
}
```

- `permission_class`: `consented` (cliente identificado) ou `redacted` (sem identificar).
- `valid_until`, dentro de `authorization`, só se o cliente impôs um prazo.

Na página, marque o bloco com `data-proof-id` e `data-permission-class`, e cada trecho autorizado com `data-proof-field`. Em `casos/index.html`, troque `data-proof-state="none"` por `"published"` na primeira prova.

**Para retirar:** preencha `withdrawn_at` e apague o bloco da página.

Apoio opcional: [questionario.md](questionario.md), [redaction-checklist.md](redaction-checklist.md) e [case-template.md](case-template.md).
