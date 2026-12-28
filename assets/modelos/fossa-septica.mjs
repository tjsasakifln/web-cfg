/** Tanque séptico, filtro anaeróbio e sumidouro pela NBR 17076:2024, só com os parâmetros publicados no guia. */
export const VAZAO_MAXIMA = 12000; // L/dia, limite de aplicação da norma
export const VAZAO_FILTRO = 1500; // L/dia: o guia só publica o tempo de detenção do filtro até aqui
export const IV = 1.6; // meio suporte ainda não definido
export const LODO_FRESCO = 1; // L/pessoa/dia, igual em toda a tabela 1 residencial
export const PROFUNDIDADE_SUMIDOURO = 3.5; // m
export const DIAMETRO_TANQUE = 1.1; // m

/** Tabela 1: contribuição de esgoto, em L/pessoa/dia. */
export const CONTRIBUICAO = { alto: 160, medio: 130, baixo: 100, rural: 100 };
/** Tabela A.1: [contribuição diária até, T em dias]. */
export const DETENCAO = [[1500, 1], [3000, 0.92], [4500, 0.83], [6000, 0.75], [7500, 0.67], [9000, 0.58], [12000, 0.5]];
/** Tabela A.2: K em dias, por anos entre limpezas; colunas até 10 °C, 10 a 20 °C e acima de 20 °C. */
export const LODO = { 1: [94, 65, 57], 2: [134, 105, 97], 3: [174, 145, 137], 4: [214, 185, 177], 5: [254, 225, 217] };
/** O tanque muda de coluna em 10 e 20 °C; o filtro, em 15 e 25 °C. As cinco faixas atendem aos dois. */
export const TEMPERATURA = {
  ate10: { coluna: 0, filtro: 1.17 },
  ate15: { coluna: 1, filtro: 1.17 },
  ate20: { coluna: 1, filtro: 1 },
  ate25: { coluna: 2, filtro: 1 },
  mais25: { coluna: 2, filtro: 0.92 },
};
/** Tabela A.3: [volume útil até (L), profundidade mínima, profundidade máxima (m)]. */
export const PROFUNDIDADE = [[6000, 1.2, 2.2], [10000, 1.5, 2.5], [Infinity, 1.8, 2.8]];

export class EntradaInvalida extends RangeError {
  constructor(campo, mensagem) {
    super(mensagem);
    this.campo = campo;
  }
}

const formatar = (valor, casas = 2, minimo = 0) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: casas, minimumFractionDigits: minimo }).format(valor);
/** Arredonda para cima, a favor da segurança, sem subir por erro de ponto flutuante. */
const acima = (valor, passo) => Math.ceil(valor / passo - 1e-9) * passo;

function numero(entrada, campo, nome) {
  const texto = String(entrada[campo] ?? '').trim();
  if (!/^\d+(?:[.,]\d+)?$/.test(texto)) throw new EntradaInvalida(campo, `Preencha ${nome} com um número, sem ponto de milhar.`);
  return Number(texto.replace(',', '.'));
}
const vazio = (entrada, campo) => String(entrada[campo] ?? '').trim() === '';

/** Diâmetro interno de um tanque cilíndrico, arredondado para cima a cada 5 cm. */
export const diametroCilindro = (litros, altura) => acima(Math.sqrt((4 * litros) / 1000 / (Math.PI * altura)), 0.05);

function calcularSumidouro(entrada, vazao) {
  if (vazio(entrada, 'taxa')) return null;
  const taxa = numero(entrada, 'taxa', 'a taxa de infiltração');
  if (!(taxa > 0 && taxa <= 1)) {
    throw new EntradaInvalida('taxa', 'Informe a taxa em m³/m²/dia, maior que 0 e até 1. Se o teste trouxe L/m²/dia, divida por 1.000. Se trouxe min/m, peça a taxa a quem fez o ensaio.');
  }
  const diametro = numero(entrada, 'diametro', 'o diâmetro do sumidouro');
  if (!(diametro >= 1 && diametro <= 10)) throw new EntradaInvalida('diametro', 'Informe o diâmetro interno entre 1 m, mínimo da norma, e 10 m.');
  const area = vazao / 1000 / taxa;
  const fundo = (Math.PI * diametro ** 2) / 4;
  const parede = Math.max(0, area - fundo);
  return { taxa, diametro, area, fundo, parede, altura: parede / (Math.PI * diametro) };
}

export function calcularSistema(entrada) {
  const pessoas = numero(entrada, 'pessoas', 'o número de pessoas');
  if (!Number.isInteger(pessoas) || pessoas < 1) throw new EntradaInvalida('pessoas', 'Informe um número inteiro de pessoas, a partir de 1.');
  const medida = !vazio(entrada, 'contribuicao');
  const q = medida ? numero(entrada, 'contribuicao', 'a contribuição medida') : CONTRIBUICAO[entrada.padrao];
  if (q === undefined) throw new EntradaInvalida('padrao', 'Escolha o padrão da casa.');
  if (!(q > 0)) throw new EntradaInvalida('contribuicao', 'Informe uma contribuição maior que zero ou deixe em branco.');
  const vazao = pessoas * q;
  if (vazao > VAZAO_MAXIMA) {
    throw new EntradaInvalida(medida ? 'contribuicao' : 'pessoas', `São ${formatar(vazao)} L por dia. A NBR 17076 vale até ${formatar(VAZAO_MAXIMA)} L por dia.`);
  }
  const clima = TEMPERATURA[entrada.temperatura];
  if (!clima) throw new EntradaInvalida('temperatura', 'Escolha a temperatura do mês mais frio.');
  const taxasLodo = LODO[entrada.limpeza];
  if (!taxasLodo) throw new EntradaInvalida('limpeza', 'Escolha o intervalo entre limpezas.');

  const detencao = DETENCAO.find(([ate]) => vazao <= ate)[1];
  const lodo = taxasLodo[clima.coluna];
  const tanque = 1000 + pessoas * (q * detencao + lodo * LODO_FRESCO);
  const [, minima, maxima] = PROFUNDIDADE.find(([ate]) => tanque <= ate);
  const filtro = vazao <= VAZAO_FILTRO ? IV * vazao * clima.filtro : null;
  return {
    pessoas, q, vazao, detencao, lodo, tanque, minima, maxima, filtro,
    detencaoFiltro: filtro === null ? null : clima.filtro,
    diametroTanque: Math.max(DIAMETRO_TANQUE, diametroCilindro(tanque, minima)),
    sumidouro: calcularSumidouro(entrada, vazao),
  };
}

function textosSumidouro(r) {
  const s = r.sumidouro;
  if (!s) {
    return {
      'sumidouro-total': 'Falta o teste',
      'sumidouro-partes': 'A área só sai com a taxa do teste de percolação do terreno.',
      'conta-sumidouro': `A = Q ÷ Tx, com Q = ${formatar(r.vazao / 1000, 3)} m³/dia. Informe a taxa (Tx) do teste de percolação para ver a área.`,
    };
  }
  const area = (valor) => `${formatar(acima(valor, 0.01))} m²`;
  let forma;
  if (s.parede === 0) {
    forma = `Com ${formatar(s.diametro, 2, 2)} m de diâmetro, o fundo sozinho já tem ${formatar(s.fundo)} m².`;
  } else {
    const altura = acima(s.altura, 0.01);
    forma = `Com ${formatar(s.diametro, 2, 2)} m de diâmetro, o fundo dá ${formatar(s.fundo)} m² e a parede precisa de ${formatar(s.parede)} m², ou ${formatar(altura, 2, 2)} m de altura útil.`;
    forma += altura > PROFUNDIDADE_SUMIDOURO
      ? ' Passa da profundidade máxima de 3,5 m: aumente o diâmetro ou use três sumidouros de 50%.'
      : ' Some a profundidade da entrada do esgoto: o poço inteiro não passa de 3,5 m.';
  }
  return {
    'sumidouro-total': area(s.area),
    'sumidouro-partes': 'em cada um de dois sumidouros, para uso alternado',
    'conta-sumidouro': `A = ${formatar(r.vazao / 1000, 3)} ÷ ${formatar(s.taxa, 4)} = ${area(s.area)} em cada um de dois sumidouros, ou ${area(s.area / 2)} em cada um de três. ${forma}`,
  };
}

export function textos(r) {
  const litros = (valor) => `${formatar(acima(valor, 1), 0)} L`;
  const n = formatar(r.pessoas);
  const q = formatar(r.q);
  const cheio = (Math.PI * r.diametroTanque ** 2 * r.minima) / 4;
  const temFiltro = r.filtro !== null;
  const saidas = {
    'tanque-total': litros(r.tanque),
    'tanque-partes': `volume útil, com ${formatar(r.minima, 2, 2)} a ${formatar(r.maxima, 2, 2)} m de profundidade útil`,
    'filtro-total': temFiltro ? litros(r.filtro) : 'No projeto',
    'filtro-partes': temFiltro
      ? 'volume útil pela fórmula, com pelo menos 1,20 m de altura útil'
      : 'Acima de 1.500 L por dia, o tempo de detenção é outro.',
    'conta-vazao': `Q = ${n} × ${q} = ${formatar(r.vazao)} L por dia.`,
    'conta-parametros': `T = ${formatar(r.detencao, 2, 2)} dia (tabela A.1), K = ${r.lodo} dias (tabela A.2) e Lf = 1 L por pessoa por dia (tabela 1).`,
    'conta-tanque': `V = 1.000 + ${n} × (${q} × ${formatar(r.detencao, 2, 2)} + ${r.lodo} × 1) = ${litros(r.tanque)}. Um tanque cilíndrico de ${formatar(r.diametroTanque, 2, 2)} m de diâmetro interno com ${formatar(r.minima, 2, 2)} m de profundidade útil tem ${formatar(cheio)} m³.`,
    'conta-filtro': temFiltro
      ? `Vu = 1,6 × ${n} × ${q} × ${formatar(r.detencaoFiltro, 2, 2)} = ${litros(r.filtro)}.`
      : 'Acima de 1.500 L por dia, o tempo de detenção vem de outra faixa do Anexo D. O volume do filtro fica para o projeto.',
    ...textosSumidouro(r),
  };
  saidas.resumo = `Tanque séptico: ${saidas['tanque-total']}. Filtro anaeróbio: ${temFiltro ? saidas['filtro-total'] : 'a definir no projeto'}. Sumidouro: ${r.sumidouro ? `${saidas['sumidouro-total']} ${saidas['sumidouro-partes']}` : 'falta a taxa do teste de percolação'}.`;
  return saidas;
}

function iniciar(raiz) {
  const form = raiz.querySelector('form');
  const status = raiz.querySelector('[data-status]');
  const saidas = raiz.querySelectorAll('[data-saida]');
  const medir = (evento) => {
    try { window.confengeTrack?.(evento, { tool: 'fossa-septica-nbr-17076' }); } catch { /* a medição não interrompe a conta */ }
  };
  let comecou = false;
  let concluiu = false;
  const iniciarMedicao = () => { if (!comecou) { comecou = true; medir('tool_start'); } };
  const limparErros = () => {
    for (const campo of form.querySelectorAll('[aria-invalid]')) campo.removeAttribute('aria-invalid');
    for (const erro of form.querySelectorAll('.wall-error')) erro.textContent = '';
  };
  const calcular = () => {
    limparErros();
    const resultado = textos(calcularSistema(Object.fromEntries(new FormData(form))));
    for (const saida of saidas) saida.textContent = resultado[saida.dataset.saida];
    return resultado;
  };
  // Um número antigo nunca fica na tela ao lado de um campo inválido.
  const tratar = (erro) => {
    if (!(erro instanceof EntradaInvalida)) throw erro;
    for (const saida of saidas) saida.textContent = saida.dataset.saida.endsWith('-partes') ? '' : '...';
    status.textContent = '';
  };

  form.addEventListener('input', () => {
    iniciarMedicao();
    status.textContent = '';
    try { calcular(); } catch (erro) { tratar(erro); }
  });
  const confirmar = () => {
    try {
      status.textContent = calcular().resumo;
      if (!concluiu) { concluiu = true; medir('tool_complete'); }
      return null;
    } catch (erro) {
      tratar(erro);
      const campo = form.elements[erro.campo];
      campo.setAttribute('aria-invalid', 'true');
      form.querySelector(`#fossa-${erro.campo}-erro`).textContent = erro.message;
      const opcoes = campo.closest('details');
      if (opcoes) opcoes.open = true;
      return campo;
    }
  };
  form.addEventListener('change', confirmar);
  form.addEventListener('submit', (evento) => {
    evento.preventDefault();
    iniciarMedicao();
    const campoInvalido = confirmar();
    if (campoInvalido) { campoInvalido.focus(); return; }
    // Tira o foco do campo para fechar o teclado do celular, que cobriria o resultado.
    form.querySelector('[type=submit]').focus({ preventScroll: true });
    raiz.querySelector('.wall-results').scrollIntoView({ block: 'nearest' });
  });
  // O navegador pode devolver valores digitados antes de recarregar a página.
  try { calcular(); } catch { form.reset(); calcular(); }
  form.querySelector('[type=submit]').disabled = false;
}

if (typeof document !== 'undefined') {
  const raiz = document.querySelector('[data-calculadora-fossa]');
  if (raiz) iniciar(raiz);
}
