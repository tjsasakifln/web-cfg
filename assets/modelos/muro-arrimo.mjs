/** Empuxo ativo de Rankine em muro de arrimo: seco, com sobrecarga e com água. */
export const GAMA_AGUA = 10; // kN/m³
export const KN_POR_TONELADA = 10;

const CAMPOS = {
  altura: { min: 0.3, max: 12, nome: 'a altura do muro', unidade: 'm' },
  comprimento: { min: 0.5, max: 500, nome: 'o comprimento do muro', unidade: 'm' },
  gama: { min: 10, max: 24, nome: 'o peso do solo', unidade: 'kN/m³' },
  gamaSaturado: { min: 14, max: 26, nome: 'o peso do solo encharcado', unidade: 'kN/m³' },
  atrito: { min: 15, max: 45, nome: 'o ângulo de atrito', unidade: 'graus' },
  sobrecarga: { min: 0, max: 100, nome: 'a carga sobre o terreno', unidade: 'kPa' },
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
  if (!/^\d+(?:[.,]\d+)?$/.test(texto)) throw new EntradaInvalida(campo, `Preencha ${nome} com um número, como 3 ou 2,5.`);
  const valor = Number(texto.replace(',', '.'));
  if (!(valor >= min && valor <= max)) {
    throw new EntradaInvalida(campo, `Informe ${nome} entre ${formatar(min)} e ${formatar(max)} ${unidade}.`);
  }
  return valor;
}

/** `agua` em branco significa água até o topo do muro. Resultados em kN por metro de muro. */
export function calcularEmpuxo(entrada) {
  const altura = ler(entrada, 'altura');
  const comprimento = ler(entrada, 'comprimento');
  const gama = ler(entrada, 'gama');
  const gamaSaturado = ler(entrada, 'gamaSaturado');
  if (gamaSaturado < gama) {
    throw new EntradaInvalida('gamaSaturado', 'O solo encharcado não pode pesar menos que o solo sem água.');
  }
  const atrito = ler(entrada, 'atrito');
  const sobrecarga = ler(entrada, 'sobrecarga');

  const textoAgua = String(entrada.agua ?? '').trim();
  let agua = altura;
  if (textoAgua !== '') {
    if (!/^\d+(?:[.,]\d+)?$/.test(textoAgua)) {
      throw new EntradaInvalida('agua', 'Preencha a altura da água com um número ou deixe em branco para água até o topo.');
    }
    agua = Number(textoAgua.replace(',', '.'));
    if (agua > altura) throw new EntradaInvalida('agua', `A água pode ir até o topo do muro, a ${formatar(altura)} m da base.`);
  }

  const ka = Math.tan(Math.PI / 4 - (atrito * Math.PI) / 360) ** 2;
  const seco = 0.5 * ka * gama * altura ** 2;
  const parcelaCarga = ka * sobrecarga * altura;

  // Acima da água o solo pesa gama; abaixo dela, o peso efetivo é o saturado menos o da água.
  const acima = altura - agua;
  const soloComAgua = ka * (
    0.5 * gama * acima ** 2
    + gama * acima * agua
    + 0.5 * (gamaSaturado - GAMA_AGUA) * agua ** 2
  );
  const parcelaAgua = 0.5 * GAMA_AGUA * agua ** 2;

  return {
    altura, comprimento, agua, ka, seco, parcelaCarga, soloComAgua, parcelaAgua,
    comCarro: seco + parcelaCarga,
    comAgua: soloComAgua + parcelaAgua,
  };
}

export const emToneladas = (empuxoPorMetro, comprimento) => (empuxoPorMetro * comprimento) / KN_POR_TONELADA;

export function textos(r) {
  const toneladas = (valor) => {
    const total = Math.round(emToneladas(valor, r.comprimento) * 100) / 100;
    return `${formatar(total)} ${total < 2 ? 'tonelada' : 'toneladas'}`;
  };
  const porMetro = (valor) => `${formatar(valor)} kN por metro`;
  const aguaNoTopo = r.agua === r.altura;
  return {
    'seco-total': toneladas(r.seco),
    'seco-metro': porMetro(r.seco),
    'seco-partes': 'Só o solo.',
    'carro-total': toneladas(r.comCarro),
    'carro-metro': porMetro(r.comCarro),
    'carro-partes': `Solo: ${formatar(emToneladas(r.seco, r.comprimento))} t. Carga em cima: ${formatar(emToneladas(r.parcelaCarga, r.comprimento))} t.`,
    'agua-total': toneladas(r.comAgua),
    'agua-metro': porMetro(r.comAgua),
    'agua-partes': `Água: ${formatar(emToneladas(r.parcelaAgua, r.comprimento))} t. Solo: ${formatar(emToneladas(r.soloComAgua, r.comprimento))} t.`,
    resumo: `Muro de ${formatar(r.altura)} m de altura e ${formatar(r.comprimento)} m de comprimento, com água ${aguaNoTopo ? 'até o topo' : `até ${formatar(r.agua)} m da base`}. Empurrão total: ${toneladas(r.seco)} seco, ${toneladas(r.comCarro)} com carro e ${toneladas(r.comAgua)} com água.`,
  };
}

function iniciar(raiz) {
  const form = raiz.querySelector('form');
  const status = raiz.querySelector('[data-status]');
  const saidas = raiz.querySelectorAll('[data-saida]');
  const ferramenta = { tool: 'muro-arrimo-empuxo' };
  const medir = (evento) => {
    try { window.confengeTrack?.(evento, ferramenta); } catch { /* a medição não interrompe a conta */ }
  };
  let comecou = false;
  let concluiu = false;
  const iniciarMedicao = () => { if (!comecou) { comecou = true; medir('tool_start'); } };

  const limparErros = () => {
    for (const campo of form.querySelectorAll('[aria-invalid]')) campo.removeAttribute('aria-invalid');
    for (const erro of form.querySelectorAll('.wall-error')) erro.textContent = '';
  };
  const marcarErro = (erro) => {
    const campo = form.elements[erro.campo];
    campo.setAttribute('aria-invalid', 'true');
    form.querySelector(`#muro-${erro.campo}-erro`).textContent = erro.message;
    const opcoes = campo.closest('details');
    if (opcoes) opcoes.open = true;
    return campo;
  };
  const calcular = () => {
    limparErros();
    const resultado = textos(calcularEmpuxo(Object.fromEntries(new FormData(form))));
    for (const saida of saidas) saida.textContent = resultado[saida.dataset.saida];
    return resultado;
  };
  // Um número antigo nunca fica na tela ao lado de um campo inválido.
  const apagar = () => { for (const saida of saidas) saida.textContent = saida.dataset.saida.endsWith('-total') ? '...' : ''; };

  form.addEventListener('input', () => {
    iniciarMedicao();
    status.textContent = '';
    try { calcular(); } catch (erro) {
      if (!(erro instanceof EntradaInvalida)) throw erro;
      apagar();
    }
  });
  const confirmar = () => {
    try {
      status.textContent = calcular().resumo;
      if (!concluiu) { concluiu = true; medir('tool_complete'); }
      return null;
    } catch (erro) {
      if (!(erro instanceof EntradaInvalida)) throw erro;
      apagar();
      status.textContent = '';
      return marcarErro(erro);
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
  const raiz = document.querySelector('[data-calculadora-muro]');
  if (raiz) iniciar(raiz);
}
