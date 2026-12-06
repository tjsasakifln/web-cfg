import saxes from '../../ferramentas/editor-svg/vendor/saxes-6.0.0.browser.mjs';

const KML_NS = 'http://www.opengis.net/kml/2.2';
const KML_NAMESPACES = new Set(['', KML_NS, 'http://earth.google.com/kml/2.0', 'http://earth.google.com/kml/2.1']);
const GX_NS = 'http://www.google.com/kml/ext/2.2';
const children = (node, tag) => (node?.elements ?? []).filter(x => x.localName === tag && x.namespace === node.namespace);
const first = (node, tag) => children(node, tag)[0];
const textValue = node => node?.content.map(part => typeof part === 'string' ? part : textValue(part)).join('') ?? '';
const textOf = (node, tag) => textValue(first(node, tag)).trim();
const scalar = (value) => typeof value === 'number' || typeof value === 'boolean' || typeof value === 'string';
const xmlEscape = (text) => String(text).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'})[c]);
const coordinateFormat = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;
const samePoint = (a,b) => a[0] === b[0] && a[1] === b[1];

function position(src) {
  if (!Array.isArray(src) || src.length < 2 || !Number.isFinite(src[0]) || !Number.isFinite(src[1]) ||
      Math.abs(src[0]) > 180 || Math.abs(src[1]) > 90) throw new RangeError('Há coordenadas fora dos limites de longitude e latitude.');
  return src.slice(0,2);
}

function readPlacemarks(source) {
  const invalid = () => { throw new Error('Não foi possível ler o XML como KML.'); };
  if (typeof source !== 'string') invalid();
  if (source.length > 5 * 1024 * 1024) throw new RangeError('Escolha um arquivo KML com até 5 MiB.');

  // Interpret XML as data only. No browser DOM nodes are created or attached.
  const parser = new saxes.SaxesParser({ xmlns: true });
  const stack = [];
  const marks = [];
  let namespace;
  let count = 0;
  parser.on('error', invalid);
  parser.on('doctype', () => { throw new Error('O KML contém uma declaração XML não suportada.'); });
  parser.on('opentag', ({ local, uri, attributes }) => {
    if (++count > 100000 || stack.length >= 128) throw new RangeError('O KML tem uma estrutura XML grande demais.');
    if (!stack.length) {
      if (local !== 'kml' || !KML_NAMESPACES.has(uri)) invalid();
      namespace = uri;
    }
    if (local === 'NetworkLink') throw new Error('Remova os links externos (NetworkLink) e salve as feições no arquivo.');

    const node = { localName: local, namespace: uri, name: attributes.name?.value, elements: [], content: [] };
    const parent = stack.at(-1);
    if (parent) {
      parent.elements.push(node);
      parent.content.push(node);
    }
    if (local === 'Placemark' && uri === namespace) {
      marks.push(node);
      if (marks.length > 2500) throw new RangeError('O KML deve conter de 1 a 2.500 marcas (Placemark).');
    }
    stack.push(node);
  });
  parser.on('closetag', () => { stack.pop(); });
  const addText = value => { stack.at(-1)?.content.push(value); };
  parser.on('text', addText);
  parser.on('cdata', addText);
  parser.write(source).close();
  if (!marks.length) throw new RangeError('O KML deve conter de 1 a 2.500 marcas (Placemark).');
  return marks;
}

export function parseKml(source) {
  const marks = readPlacemarks(source);
  let vertices = 0;
  const coords = (node) => {
    const text = textOf(node, 'coordinates');
    if (!text) throw new Error('Encontrei uma geometria sem coordenadas.');
    return text.split(/\s+/).map(tuple => {
      if (++vertices > 100000) throw new RangeError('O KML precisa ter até 100.000 vértices.');
      const v = tuple.split(',');
      if (v.length < 2 || v.length > 3 || v.some(m => !coordinateFormat.test(m))) throw new Error('O KML contém um par de coordenadas inválido.');
      return position(v.map(Number));
    });
  };
  function ring(boundary) {
    const c = coords(first(boundary,'LinearRing'));
    if (c.length < 4 || !samePoint(c[0],c.at(-1))) throw new Error('Feche os anéis do polígono no arquivo de origem.');
    return c;
  }
  const features = marks.map(placemark => {
    const geometries = placemark.elements.filter(x=>
      (x.namespace === placemark.namespace && ['Point','LineString','Polygon','MultiGeometry','Model','Track','MultiTrack'].includes(x.localName)) ||
      (x.namespace === GX_NS && ['Track','MultiTrack'].includes(x.localName)));
    if (geometries.length !== 1) throw new Error('Use uma geometria de ponto, linha ou polígono por marca.');
    const [node] = geometries;
    let geometry;
    if (node.localName === 'Point') {
      const c = coords(node);
      if(c.length!==1) throw new Error('Uma marca do tipo ponto deve ter um único par de coordenadas.');
      geometry={type:'Point',coordinates:c[0]};
    } else if (node.localName === 'LineString') {
      const c=coords(node);
      if (c.length<2) throw new Error('Uma linha precisa ter pelo menos dois vértices.');
      geometry={type:'LineString',coordinates:c};
    } else if (node.localName === 'Polygon') {
      geometry={type:'Polygon',coordinates:[ring(first(node,'outerBoundaryIs')),...children(node,'innerBoundaryIs').map(ring)]};
    } else {
      throw new Error('Este conversor aceita KML de pontos, linhas e polígonos simples. Exporte a camada com uma geometria por marca.');
    }
    const props = Object.create(null);
    for(const name of ['name','description']) {
      const val=textOf(placemark,name);
      if(val) props[name]=val;
    }
    const ex=first(placemark,'ExtendedData');
    for(const item of [...children(ex,'Data'),...children(ex,'SchemaData').flatMap(c=>children(c,'SimpleData'))]){
      const key=item.name;
      if(key && key.length<=128 && !Object.hasOwn(props,key) && !['__proto__','prototype','constructor'].includes(key)){
        props[key] = item.localName==='Data' ? textOf(item,'value') : textValue(item).trim();
      }
    }
    return {type:'Feature',properties:props,geometry};
  });
  return {type:'FeatureCollection',features};
}

export function toKml(collection) {
  if (collection?.type!=='FeatureCollection' || !collection.features.length || collection.features.length>2500) throw new Error('A camada deve ter de 1 a 2.500 feições.');
  let vertices=0;
  const point=(p)=>{
    if (++vertices>100000) throw new RangeError('O resultado deve ter até 100.000 vértices.');
    return position(p).join(',');
  };
  const line = (p) => p.map(point).join(' ');
  const ring = (tag,p) => `<${tag}><LinearRing><coordinates>${line(p)}</coordinates></LinearRing></${tag}>`;
  const geo = (type,p) => {
    if(type==='Point')return `<Point><coordinates>${point(p)}</coordinates></Point>`;
    if(type==='LineString')return `<LineString><coordinates>${line(p)}</coordinates></LineString>`;
    if(type==='Polygon')return `<Polygon>${ring('outerBoundaryIs',p[0])}${p.slice(1).map(x=>ring('innerBoundaryIs',x)).join('')}</Polygon>`;
    if (['MultiPoint','MultiLineString','MultiPolygon'].includes(type)) return '<MultiGeometry>'+p.map(x=>geo(type.slice(5),x)).join('')+'</MultiGeometry>';
    throw new Error('O Shapefile tem uma feição vazia ou um tipo de geometria não suportado.');
  };
  const content=collection.features.map(f=>{
    if(!f.geometry)throw new Error('O Shapefile tem uma feição vazia.');
    const p=Object.entries(f.properties??{}).filter(([,v])=>scalar(v));
    const label=p.find(([k])=>/^(nome|name)$/i.test(k))?.[1];
    const ext=p.map(([k,v])=>`<Data name="${xmlEscape(k)}"><value>${xmlEscape(v)}</value></Data>`).join('');
    return `<Placemark>${label!==undefined?`<name>${xmlEscape(label)}</name>`:''}${ext?'<ExtendedData>'+ext+'</ExtendedData>':''}${geo(f.geometry.type,f.geometry.coordinates)}</Placemark>`;
  }).join('');
  return '<?xml version="1.0" encoding="UTF-8"?>\n'+`<kml xmlns="${KML_NS}"><Document>${content}</Document></kml>\n`;
}

export const sampleKml = `<kml xmlns="${KML_NS}"><Document><Placemark><name>Ponto didático</name><ExtendedData><Data name="uso"><value>demonstração</value></Data></ExtendedData><Point><coordinates>-48.55,-27.60</coordinates></Point></Placemark></Document></kml>`;
