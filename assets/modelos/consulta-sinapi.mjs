import { montarImportador } from '/ferramentas/orcamento-de-obras/sinapi-ui.js';
const container=document.querySelector('[data-consulta-sinapi]');
if (container) montarImportador(container, null, {consulta:true});
