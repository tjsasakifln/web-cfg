const decimal = (value, min, max, label) => {
  const text = String(value ?? '').trim();
  if (!/^\d+(?:[.,]\d+)?$/.test(text)) throw new RangeError(`Preencha ${label} com um número.`);
  const n = Number(text.replace(',', '.'));
  if (!(n >= min && n <= max)) throw new RangeError(`${label} deve ficar entre ${min} e ${max}.`);
  return n;
};

export function calcularPecas(input) {
  const largura = decimal(input.comprimento, 0.01, 500, 'o comprimento da parede (m)');
  const altura = decimal(input.altura, 0.01, 30, 'a altura da parede (m)');
  const bruto = largura * altura;
  const aberturas = decimal(input.aberturas, 0, 15000, 'a área das aberturas (m²)');
  if (aberturas >= bruto) throw new RangeError('A área das aberturas deve ser menor que a área bruta da parede.');
  const pecaComprimento = decimal(input.pecaComprimento, 10, 1500, 'o comprimento da peça (mm)');
  const pecaAltura = decimal(input.pecaAltura, 10, 1500, 'a altura da peça (mm)');
  const junta = decimal(input.junta, 0, 50, 'a espessura da junta (mm)');
  const perda = decimal(input.perda, 0, 100, 'a perda (%)');
  const liquida = bruto - aberturas;
  const areaModulo = ((pecaComprimento+junta)*(pecaAltura+junta))/1e6;
  const consumo = 1 / areaModulo;
  const teoricas = liquida * consumo;
  const quant = teoricas * (1 + perda/100);
  const arredondadas = Math.ceil(quant - Math.abs(quant) * Number.EPSILON * 8);
  return { bruto, liquida, areaModulo, consumo, teoricas, arredondadas };
}

if (typeof document !== 'undefined') {
  const root = document.querySelector('[data-calculadora-alvenaria]');
  if (root) {
    const form = root.querySelector('form');
    const p = root.querySelector('[data-resultado]');
    const fmt = (value, max = 2) => new Intl.NumberFormat('pt-BR', {maximumFractionDigits: max}).format(value);
    form.querySelector('[type=submit]').disabled = false;
    form.addEventListener('input', () => { p.textContent = ''; });
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      try {
        const r = calcularPecas(Object.fromEntries(new FormData(form)));
        p.textContent = `${fmt(r.arredondadas,0)} peças para compra. Área líquida de ${fmt(r.liquida)} m², consumo teórico de ${fmt(r.consumo)} peças/m² e ${fmt(r.teoricas)} peças antes da perda.`;
      } catch (err) {
        p.textContent = err instanceof RangeError ? err.message : 'Não foi possível fazer a estimativa. Confira as medidas.';
      }
    });
  }
}
