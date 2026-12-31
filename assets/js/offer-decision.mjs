/* Internal page: answers a request through the signed link of its alert. The
   key travels in the fragment and in the POST body, never in a server URL. */
import { money } from './offer-checkout.mjs';
const $ = id => document.getElementById(id);
const [, orderId, key] = /^#([0-9a-f-]{36})\.([\w-]{43})$/.exec(location.hash) || [];
const STATES = { requested: 'Aguardando sua resposta. Nada foi cobrado.', creating: 'Abrindo o pagamento.', review: 'O Mercado Pago não respondeu. Tente aceitar de novo em um minuto.',
  pending: 'Aceito. O cliente recebeu o link de pagamento por e-mail.', paid: 'Pago.', declined: 'Recusado. O cliente foi avisado por e-mail.', refunded: 'Devolvido.', failed: 'Pagamento não concluído.' };
const ERRORS = { ORDER_NOT_FOUND: 'Link inválido ou pedido não encontrado.', ALREADY_DECIDED: 'Este pedido já foi respondido.', BALANCE_NOT_AVAILABLE: 'Não há saldo a cobrar neste pedido.' };
async function call(action, extra = {}) {
  const response = await fetch('/api/web/project-orders?op=service-decision', { method: 'POST', cache: 'no-store', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ orderId, key, action, ...extra }) });
  const data = await response.json();
  if (!response.ok) throw Error(ERRORS[data.error] || 'Não deu certo agora. Tente de novo em um minuto.');
  return data;
}
function show(o) {
  $('dc-order').hidden = false; $('dc-title').textContent = o.offerName; $('dc-state').textContent = STATES[o.status] || o.message;
  const c = o.customer, facts = [['Opção', o.optionLabel], ['Resposta', o.answerLabel], ['Preço', money(o.totalCents)], ['A pagar agora', money(o.amountCents)],
    ['Prazo publicado', o.deadlineLabel], ['Cliente', c.name], ['Local', `${c.city}/${c.state}`], ['Telefone', c.phone], ['E-mail', c.email], ['Informações', c.reference],
    ['Saldo', o.balance ? `${money(o.balance.amountCents)}, ${o.balance.status === 'paid' ? 'pago' : 'link enviado ao cliente'}` : '']].filter(([, v]) => v);
  $('dc-facts').replaceChildren(...facts.map(([t, v]) => { const row = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd');
    dt.textContent = `${t}:`; dd.textContent = v; row.append(dt, dd); return row; }));
  $('dc-files').replaceChildren(...o.files.map(f => { const li = document.createElement('li'), a = document.createElement('a'), u = new URL(f.url);
    a.href = u.pathname + u.search; a.textContent = f.name; li.append(a); return li; }));
  $('dc-answer').hidden = !['requested', 'review'].includes(o.status); $('dc-extra-row').hidden = !o.acceptsExtra;
  $('dc-balance-row').hidden = !(o.status === 'paid' && o.balanceCents > 0 && !o.balance);
}
if (typeof document !== 'undefined' && $('dc-order')) {
  const run = async (action, extra) => {
    for (const b of document.querySelectorAll('#dc-order button')) b.disabled = true;
    try { show(await call(action, extra)); } catch (error) { $('dc-state').textContent = error.message; }
    for (const b of document.querySelectorAll('#dc-order button')) b.disabled = false;
  };
  if (!key) $('dc-state').textContent = ERRORS.ORDER_NOT_FOUND; else run('view');
  $('dc-approve').addEventListener('click', () => { const reais = Math.round(Number($('dc-extra').value) || 0); run('approve', reais > 0 && !$('dc-extra-row').hidden ? { extraCents: reais * 100 } : {}); });
  $('dc-decline').addEventListener('click', () => { if (confirm('Recusar este pedido? O cliente será avisado por e-mail.')) run('decline'); });
  $('dc-balance').addEventListener('click', () => { if (confirm('Enviar ao cliente o link para pagar o saldo?')) run('balance'); });
}
