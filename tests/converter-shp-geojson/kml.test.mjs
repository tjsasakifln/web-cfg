import assert from 'node:assert/strict';
import test from 'node:test';
import { parseKml, sampleKml, toKml } from '../../assets/modelos/geo-kml-core.mjs';

test('converts the public example to GeoJSON and recovers it from KML', () => {
  const parsed = parseKml(sampleKml);
  assert.equal(parsed.type, 'FeatureCollection');
  assert.equal(parsed.features.length, 1);
  assert.deepEqual(parsed.features[0].geometry, { type: 'Point', coordinates: [-48.55, -27.6] });
  assert.equal(parsed.features[0].properties.uso, 'demonstração');
  assert.deepEqual(parseKml(toKml(parsed)), parsed);
});

test('reads ordered text and CDATA in prefixed KML as plain data', () => {
  const { features: [feature] } = parseKml(`<k:kml xmlns:k="http://www.opengis.net/kml/2.2">
    <k:Placemark><k:description>Uma <![CDATA[<nota>]]><k:span>linha &amp; texto</k:span> final</k:description>
      <k:LineString><k:coordinates>1,2,30 3,4,50</k:coordinates></k:LineString>
      <k:ExtendedData><k:Data name="status"><k:value>ok</k:value></k:Data>
      <k:SchemaData><k:SimpleData name="etapa">obra</k:SimpleData></k:SchemaData></k:ExtendedData>
    </k:Placemark></k:kml>`);
  assert.equal(feature.properties.description, 'Uma <nota>linha & texto final');
  assert.equal(feature.properties.status, 'ok');
  assert.equal(feature.properties.etapa, 'obra');
  assert.deepEqual(feature.geometry, { type: 'LineString', coordinates: [[1, 2], [3, 4]] });
});

test('only accepts KML and rejects DTD, external links, and malformed XML', () => {
  assert.throws(() => parseKml('<html><p>Texto</p></html>'), /Não foi possível ler/);
  assert.throws(() => parseKml('<kml xmlns="urn:outro"></kml>'), /Não foi possível ler/);
  assert.throws(() => parseKml('<!DOCTYPE kml><kml/>'), /declaração XML não suportada/);
  assert.throws(() => parseKml('<kml><NetworkLink/></kml>'), /Remova os links externos/);
  assert.throws(() => parseKml('<kml><Placemark></kml>'), /Não foi possível ler/);
  const deep = '<kml>' + '<Folder>'.repeat(128) + '</Folder>'.repeat(128) + '</kml>';
  assert.throws(() => parseKml(deep), /estrutura XML grande demais/);
});
