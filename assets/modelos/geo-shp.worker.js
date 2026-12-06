/* Reuse the pinned local Mapshaper engine for a fixed Shapefile export. */
self.window = self;
importScripts('/ferramentas/converter-shp-geojson/vendor/mapshaper-modules-0.8.7.js');
importScripts('/ferramentas/converter-shp-geojson/vendor/mapshaper-0.8.7.js');
const wgs84 = 'GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],PRIMEM["Greenwich",0],UNIT["degree",0.017453292519943295]]';
const encode = new TextEncoder();
self.onmessage = ({data}) => {
  try {
    if (data?.type !== 'FeatureCollection' || !data.features?.length) throw new Error('Camada sem feições.');
    const kinds = new Set(data.features.map(f => f.geometry.type));
    if (kinds.size!==1) throw new Error('Separe os pontos, linhas e polígonos em KMLs diferentes para exportar o SHP.');
    const api = self.mapshaper.internal;
    const dataset = api.importGeoJSON(data);
    api.buildTopology(dataset);
    dataset.layers[0].name = 'camada';
    const out = api.exportShapefile(dataset,{ encoding:'utf8' });
    const files = [];
    const required = new Set(['shp','shx','dbf']);
    for(const v of out){
      const extension = /\.(shp|shx|dbf)$/i.exec(v.filename || '')?.[1]?.toLowerCase();
      if (!extension || !required.delete(extension)) continue;
      const bytes=ArrayBuffer.isView(v.content)
        ? new Uint8Array(v.content.buffer,v.content.byteOffset,v.content.byteLength).slice()
        : new Uint8Array(v.content);
      if(!bytes.length) throw new Error('Não foi possível montar a camada SHP.');
      files.push([`camada.${extension}`,bytes]);
    }
    if(required.size)throw new Error('Não foi possível gerar todos os arquivos do Shapefile.');
    files.push(['camada.prj',encode.encode(wgs84)],['camada.cpg',encode.encode('UTF-8')]);
    self.postMessage({ok:true,files},files.map(([,bytes])=>bytes.buffer));
  } catch (error) {
    self.postMessage({ok:false,error:error?.message || 'Falha ao converter a camada.'});
  }
};
