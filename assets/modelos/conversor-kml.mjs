import { parseKml, toKml, sampleKml } from './geo-kml-core.mjs';
import { storedZip, createDemoZip } from '/ferramentas/converter-shp-geojson/demo.mjs';
import { parseShapefileZip } from '/ferramentas/converter-shp-geojson/read-zip.mjs';
import { normalizeLayers } from '/ferramentas/converter-shp-geojson/projecao.mjs';
const root = document.querySelector('[data-conversor-kml]');
if (root) {
  const form = root.querySelector('form');
  const mode = form.elements.operacao, file = form.elements.arquivo;
  const status = root.querySelector('[data-converter-status]');
  const download = root.querySelector('[data-converter-download]');
  const example = root.querySelector('[data-converter-example]');
  example.disabled=form.querySelector('[type=submit]').disabled=false;
  let url = '', busy = false;
  const clear = () => {
    if (url) URL.revokeObjectURL(url);
    url = '';
    download.hidden = true;
    download.removeAttribute('href');
    status.textContent = '';
  };
  const makeShp = (data) => new Promise((resolve,reject)=>{
    const w = new Worker(new URL('./geo-shp.worker.js',import.meta.url));
    const stop = setTimeout(()=>done(new Error('Conversão demorada. Tente uma camada menor.')),20000);
    const done = (err,files) => { clearTimeout(stop); w.terminate(); if(err)reject(err);else resolve(files); };
    w.onerror = () => done(new Error('Não foi possível carregar o conversor local.'));
    w.onmessage = ({data:r}) => r?.ok ? done(null,r.files) : done(new Error(r?.error || 'Conversão inválida.'));
    w.postMessage(data);
  });
  async function run(demo) {
    if(busy)return;
    clear();
    busy=true;
    mode.disabled=file.disabled=example.disabled=form.querySelector('[type=submit]').disabled=true;
    status.textContent='Convertendo no navegador…';
    try {
      let blob,name,n;
      const item=file.files[0], op=mode.value;
      if(op==='shp-kml'){
        if(!demo && (!item || !/\.zip$/i.test(item.name) || item.size>10*1024*1024))throw new Error('Escolha um ZIP de Shapefile com até 10 MiB.');
        const buf = demo ? createDemoZip().buffer : await item.arrayBuffer();
        const {layer}=await parseShapefileZip(buf);
        const [normalized]=normalizeLayers(layer,{maxFeatures:2500});
        n=normalized.features.length;
        blob=new Blob([toKml(normalized)],{type:'application/vnd.google-earth.kml+xml;charset=utf-8'});
        name='camada.kml';
      }else{
        if(!demo && (!item || !/\.kml$/i.test(item.name) || item.size>5*1024*1024))throw new Error('Escolha um arquivo KML com até 5 MiB.');
        const data=parseKml(demo?sampleKml:await item.text());
        n=data.features.length;
        if(op==='kml-shp'){
          const files=await makeShp(data);
          blob=new Blob([storedZip(files)],{type:'application/zip'});
          name='camada-shapefile.zip';
        }else{
          blob=new Blob([JSON.stringify(data,null,2)],{type:'application/geo+json;charset=utf-8'});
          name='camada.geojson';
        }
      }
      url=URL.createObjectURL(blob); download.href=url; download.download=name; download.hidden=false;
      status.textContent=`Resultado pronto. ${n} ${n===1?'feição convertida':'feições convertidas'} em WGS 84.`;
    }catch(error){status.textContent=error.message || 'Não foi possível converter o arquivo.';}
    finally {busy=false;mode.disabled=file.disabled=example.disabled=form.querySelector('[type=submit]').disabled=false;}
  }
  mode.addEventListener('change',()=>{clear();file.value='';file.accept=mode.value==='shp-kml'?'.zip,application/zip':'.kml';});
  file.addEventListener('change',clear);
  form.addEventListener('submit',ev=>{ev.preventDefault();void run(false);});
  example.addEventListener('click',()=>void run(true));
}
