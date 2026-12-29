// Local files pass only between the editor and its exact same-origin parent.
export const EXPORT_FORMATS = Object.freeze([
  'dwg', 'dxf', 'dwt', 'ifccad', 'ifcx', 'pdf', 'svg', 'csv', 'txt', 'json',
  'stl', 'step', 'stp', 'fbx', 'xlsx', 'ocg', 'dxex', 'zip', 'png', 'ocsfilter', 'ocslmap', 'ctb', 'stb',
]);
export const MAX_EXPORT_BYTES = 128 * 1024 * 1024;

export function exportRequest(data) {
  if (!data || data.type !== 'confenge-cad:export' ||
      typeof data.id !== 'string' || !/^[a-zA-Z0-9:_-]{1,128}$/.test(data.id)) {
    throw new Error('Solicitação de exportação inválida.');
  }
  if (typeof data.name !== 'string' || data.name.length > 512 || /[\u0000-\u001f\u007f]/.test(data.name)) {
    throw new Error('O nome do arquivo de saída é inválido.');
  }
  const name = data.name.split(/[\\/]/).pop().trim();
  const format = name.split('.').pop().toLowerCase();
  if (!name || name.startsWith('.') || !EXPORT_FORMATS.includes(format)) {
    throw new Error('O formato solicitado não está disponível nesta edição.');
  }
  let bytes;
  if (data.bytes instanceof ArrayBuffer) bytes = new Uint8Array(data.bytes);
  else if (ArrayBuffer.isView(data.bytes)) bytes = new Uint8Array(data.bytes.buffer, data.bytes.byteOffset, data.bytes.byteLength);
  else throw new Error('O editor não forneceu os dados do arquivo.');
  if (!bytes.byteLength || bytes.byteLength > MAX_EXPORT_BYTES) {
    throw new Error('A cópia deve conter dados e ter até 128 MiB.');
  }
  return { id: data.id, name, format, bytes };
}

export function currentDocument(state) {
  return state?.documents?.find(document => document.id === state.document_id && !document.start);
}

export function documentName(document) {
  // OpenCAD keeps the initial tab title after opening a named local file.
  const filename = typeof document?.path === 'string' ? document.path.split(/[\\/]/).pop() : '';
  return filename || document?.title || 'Área de desenho';
}

export function drawingWarnings(state) {
  const messages = [];
  if (Array.isArray(state?.missing_fonts) && state.missing_fonts.length) {
    messages.push('O desenho utiliza fontes que não estão disponíveis. Confira os textos antes de distribuir a cópia.');
  }
  if (Array.isArray(state?.xrefs)) {
    for (const reference of state.xrefs) {
      if (!['loaded', 'resolved', 'unloaded'].includes(String(reference.status).toLowerCase())) {
        messages.push('Confira a referência externa ' + String(reference.name || 'sem nome') + '.');
      }
    }
  }
  return messages;
}

export const MAX_DRAWING_BYTES = 64 * 1024 * 1024;
const DWG_VERSIONS = Object.freeze({ AC1012: 'DWG R13', AC1014: 'DWG R14', AC1015: 'DWG 2000', AC1018: 'DWG 2004',
  AC1021: 'DWG 2007', AC1024: 'DWG 2010', AC1027: 'DWG 2013', AC1032: 'DWG 2018' });
// An error names its next step by key; the page takes the address from this list only.
export const NEXT_TOOLS = Object.freeze({
  pdf: { href: '/bim/web/cad.html', text: 'Abrir o conversor de PDF para DWG' },
  step: { href: '/ferramentas/visualizador-step-iges/', text: 'Abrir no visualizador de STEP' },
  ifc: { href: '/bim/web/visualizador.html', text: 'Abrir no visualizador de IFC' },
  scan: { href: '/bim/web/digitalizar.html', text: 'Converter PNG ou PDF em DWG' },
  image: { href: '/bim/web/digitalizar.html', text: 'Converter a imagem em DWG' },
});
// Other files that visitors choose in place of the drawing, and where each one is handled.
const OTHER_FILES = [
  [/^%PDF/, () => ({ reason: 'other_format', message: 'Este arquivo é um PDF. Se ele saiu de um programa de CAD, extraia os traços e baixe em DWG no conversor.',
    link: 'pdf' })],
  [/^ISO-10303-21/, extension => ['stp', 'step', 'p21'].includes(extension)
    ? { reason: 'other_format', message: 'Este arquivo é um modelo STEP, e não um DWG.',
      link: 'step' }
    : { reason: 'other_format', message: 'Este arquivo é um modelo IFC, e não um DWG.',
      link: 'ifc' }],
  [/^(?:PK\u0003\u0004|Rar!|7z\u00bc\u00af)/, () => ({ reason: 'compressed', message: 'Este arquivo está compactado. Extraia o conteúdo no seu dispositivo e abra o DWG ou DXF que está dentro dele.' })],
  [/^(?:GIF8|II\*|MM\u0000\*)/, () => ({ reason: 'other_format', message: 'Este arquivo é uma imagem. Salve uma cópia em PNG ou PDF e trace a planta sobre ela para obter um DWG.',
    link: 'scan' })],
  [/^(?:\u0089PNG|\u00ff\u00d8\u00ff|RIFF[^]{4}WEBP)/, () => ({ reason: 'other_format', message: 'Este arquivo é uma imagem. Trace a planta sobre ela para obter um DWG.',
    link: 'image' })],
];
export function drawingError(reason, message, link) {
  return Object.assign(new Error(message), { reason, link });
}

/**
 * Recognizes a drawing by its first bytes. Phones and messaging apps often
 * drop or change the extension, so the name alone never refuses a file.
 */
export function describeDrawing(name, size, head) {
  if (!size) throw drawingError('empty', 'Este arquivo está vazio. Se ele veio por mensagem ou e-mail, baixe-o de novo e tente abrir.');
  const bytes = String.fromCharCode(...head.subarray(0, 512));
  const text = bytes.replace(/^\u00ef\u00bb\u00bf/, '');
  const filename = String(name || '').split(/[\\/]/).pop().trim() || 'desenho';
  const extension = /\.([a-z0-9]+)$/i.exec(filename)?.[1].toLowerCase();
  const dwg = /^AC(?:\d{4}|\d\.\d{1,2})/.exec(text)?.[0];
  const other = !dwg && OTHER_FILES.find(([signature]) => signature.test(text))?.[1](extension);
  const dxf = !dwg && !other && (extension === 'dxf' || /^AutoCAD Binary DXF/.test(text) || /^\s*(?:0\s*[\r\n]+\s*SECTION|999\s*[\r\n])/i.test(text));
  const renamed = format => extension === format ? filename : filename.replace(/(?:\.(?:dwg|dxf|bak|dwt|sv\$|bin|txt))+$/i, '') + '.' + format;
  let drawing;
  if (dwg) {
    if (!/^AC\d{4}$/.test(dwg) || dwg < 'AC1012') throw drawingError('old_version', `Este DWG foi salvo em uma versão anterior ao AutoCAD R13 (${dwg}). No seu programa de CAD, salve uma cópia como DWG 2000 a 2018 ou como DXF e abra de novo.`);
    if (dwg > 'AC1032') throw drawingError('new_version', `Este DWG usa uma versão mais nova que a 2018 (${dwg}). No seu programa de CAD, salve uma cópia como DWG 2018 ou anterior, ou como DXF, e abra de novo.`);
    drawing = { format: 'dwg', name: renamed('dwg'), version: DWG_VERSIONS[dwg] };
  } else if (dxf) {
    drawing = { format: 'dxf', name: renamed('dxf'), version: undefined };
  } else {
    if (other) throw drawingError(other.reason, other.message, other.link);
    if (['rvt', 'rfa', 'skp', 'pln', 'dgn'].includes(extension)) {
      throw drawingError('other_format', `O formato ${extension.toUpperCase()} abre no programa em que foi criado. Peça a quem enviou uma cópia exportada em DWG ou DXF.`);
    }
    throw extension === 'dwg'
      ? drawingError('damaged', 'Este arquivo não parece ser um DWG: o conteúdo não corresponde ao formato. Se ele veio por mensagem ou e-mail, baixe-o de novo ou peça outra cópia.')
      : drawingError('unrecognized', 'Este arquivo não é um DWG nem um DXF. Escolha o desenho com final .dwg ou .dxf.');
  }
  if (size > MAX_DRAWING_BYTES) {
    throw drawingError('too_large', `Este desenho tem ${Math.ceil(size / 1024 / 1024)} MB, e o editor abre até 64 MB. No seu programa de CAD, use o comando LIMPAR (PURGE) para retirar blocos e camadas sem uso, ou salve só o trecho necessário com WBLOCK, e abra a cópia.`);
  }
  return drawing;
}
