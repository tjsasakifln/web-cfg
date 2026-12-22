/** Materiais de concreto sem função estrutural, com os traços ensaiados por Barboza e Bastos (UNESP). */
export const LATA = 18; // litros
export const SACO = 50; // kg
/** Desvio-padrão da condição de preparo C (agregados em volume) e consumo mínimo da dosagem empírica. */
export const DESVIO_LATA = 7;
export const CIMENTO_MINIMO = 300;

// Tabelas 3 e 5 do estudo: por m³, cimento e água em kg, areia e brita secas em litros; por saco, em latas.
export const TRACOS = {
  e: {
    nome: 'CP II-E-32',
    linhas: {
      20: { cimento: 269, areia: 629, brita: 560, agua: 196, saco: [6.5, 5.8, 2.0], ac: 0.73 },
      25: { cimento: 292, areia: 625, brita: 569, agua: 190, saco: [5.9, 5.4, 1.8], ac: 0.65 },
      30: { cimento: 317, areia: 623, brita: 579, agua: 184, saco: [5.5, 5.1, 1.6], ac: 0.58 },
      35: { cimento: 344, areia: 614, brita: 586, agua: 186, saco: [5.0, 4.7, 1.5], ac: 0.54 },
    },
  },
  f: {
    nome: 'CP II-F-32',
    linhas: {
      20: { cimento: 305, areia: 606, brita: 560, agua: 192, saco: [5.5, 5.1, 1.8], ac: 0.63 },
      25: { cimento: 329, areia: 601, brita: 569, agua: 188, saco: [5.1, 4.8, 1.6], ac: 0.57 },
      30: { cimento: 361, areia: 588, brita: 576, agua: 191, saco: [4.5, 4.4, 1.5], ac: 0.53 },
      35: { cimento: 386, areia: 583, brita: 584, agua: 189, saco: [4.2, 4.2, 1.4], ac: 0.49 },
    },
  },
};

const CAMPOS = {
  comprimento: { min: 0.1, max: 200, nome: 'o comprimento', unidade: 'm' },
  largura: { min: 0.1, max: 100, nome: 'a largura', unidade: 'm' },
  espessura: { min: 3, max: 30, nome: 'a espessura', unidade: 'cm' },
  perda: { min: 0, max: 30, nome: 'a perda', unidade: '%' },
};

export class EntradaInvalida extends RangeError {
  constructor(campo, mensagem) {
    super(mensagem);
    this.campo = campo;
  }
}

const formatar = (valor, casas = 2) => new Intl.NumberFormat('pt-BR', { maximumFractionDigits: casas }).format(valor);

function ler(entrada, campo) {
  const { min, max, nome, unidade } = CAMPOS[campo];
  const texto = String(entrada[campo] ?? '').trim();
  if (!/^\d+(?:[.,]\d+)?$/.test(texto)) throw new EntradaInvalida(campo, `Preencha ${nome} com um número, como 8 ou 2,5.`);
  const valor = Number(texto.replace(',', '.'));
  if (!(valor >= min && valor <= max)) {
    throw new EntradaInvalida(campo, `Informe ${nome} entre ${formatar(min)} e ${formatar(max)} ${unidade}.`);
  }
  return valor;
}

/** Resistência característica esperada quando os agregados são medidos em lata. */
export const fckNaLata = (media) => media - 1.65 * DESVIO_LATA;

export function classeNaLata(media, cimento) {
  const fck = fckNaLata(media);
  if (cimento < CIMENTO_MINIMO || fck < 10) return null;
  return fck >= 15 ? 'C15' : 'C10';
}

export function calcularMateriais(entrada) {
  const comprimento = ler(entrada, 'comprimento');
  const largura = ler(entrada, 'largura');
  const espessura = ler(entrada, 'espessura');
  const perda = ler(entrada, 'perda');
  const tipo = TRACOS[entrada.cimento];
  if (!tipo) throw new EntradaInvalida('cimento', 'Escolha o cimento.');
  const media = Number(entrada.media);
  const traco = tipo.linhas[media];
  if (!traco) throw new EntradaInvalida('media', 'Escolha a resistência média.');

  const geometrico = (comprimento * largura * espessura) / 100;
  const volume = geometrico * (1 + perda / 100);
  const cimento = traco.cimento * volume;
  return {
    volume, geometrico, media, traco, nome: tipo.nome, cimento,
    sacos: Math.ceil(cimento / SACO - 1e-9),
    areia: traco.areia * volume,
    brita: traco.brita * volume,
    agua: traco.agua * volume,
    fck: fckNaLata(media),
    classe: classeNaLata(media, traco.cimento),
  };
}

export function textos(r) {
  const latas = (litros) => `${formatar(Math.ceil(litros / LATA - 1e-9), 0)} latas de 18 L`;
  const metros = (litros) => `${formatar(litros / 1000)} m³`;
  const [areia, brita, agua] = r.traco.saco;
  const sacos = `${formatar(r.sacos, 0)} ${r.sacos === 1 ? 'saco' : 'sacos'}`;
  const uso = r.classe
    ? `Medido em lata, o fck esperado fica perto de ${formatar(r.fck, 0)} MPa: serve como ${r.classe}, sem função estrutural.`
    : `Medido em lata, este traço não alcança nem C10 com segurança. Escolha uma resistência média maior.`;
  return {
    'cimento-total': sacos,
    'cimento-partes': `${formatar(r.cimento, 0)} kg, em sacos de 50 kg`,
    'areia-total': metros(r.areia),
    'areia-partes': latas(r.areia),
    'brita-total': metros(r.brita),
    'brita-partes': latas(r.brita),
    'agua-total': `${formatar(r.agua, 0)} L`,
    'agua-partes': 'no máximo, com areia seca',
    volume: `${formatar(r.volume, 3)} m³ de concreto, já com a perda.`,
    receita: `Por saco de cimento: ${formatar(areia, 1)} latas de areia, ${formatar(brita, 1)} de brita 1, ${formatar(agua, 1)} de água e 630 ml de aditivo plastificante.`,
    uso,
    resumo: `${sacos} de cimento, ${metros(r.areia)} de areia, ${metros(r.brita)} de brita e ${formatar(r.agua, 0)} litros de água. ${uso}`,
  };
}

function iniciar(raiz) {
  const form = raiz.querySelector('form');
  const status = raiz.querySelector('[data-status]');
  const saidas = raiz.querySelectorAll('[data-saida]');
  const medir = (evento) => {
    try { window.confengeTrack?.(evento, { tool: 'traco-concreto-materiais' }); } catch { /* a medição não interrompe a conta */ }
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
    const resultado = textos(calcularMateriais(Object.fromEntries(new FormData(form))));
    for (const saida of saidas) saida.textContent = resultado[saida.dataset.saida];
    return resultado;
  };
  // Um número antigo nunca fica na tela ao lado de um campo inválido.
  const apagar = () => { for (const saida of saidas) saida.textContent = saida.dataset.saida.endsWith('-total') ? '...' : ''; };
  const tratar = (erro) => {
    if (!(erro instanceof EntradaInvalida)) throw erro;
    apagar();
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
      form.querySelector(`#traco-${erro.campo}-erro`).textContent = erro.message;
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
  const raiz = document.querySelector('[data-calculadora-traco]');
  if (raiz) iniciar(raiz);
}
