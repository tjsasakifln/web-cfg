'use strict';

// Links for the team that work without a login: each one carries a signature
// of exactly one order action or one file, derived from a private server key.
const { createHmac } = require('node:crypto');
const { sameSecret } = require('./service-policy.cjs');

const SITE = 'https://confenge.com.br';
function createServiceLinks({ secret }) {
  const sign = value => createHmac('sha256', secret).update(`confenge-service/1:${value}`).digest('base64url');
  const decisionKey = id => sign(`decision:${id}`);
  const fileKey = (id, file) => sign(`file:${id}:${file}`);
  return {
    validDecision: (id, key) => sameSecret(decisionKey(id), key),
    validFile: (id, file, key) => sameSecret(fileKey(id, file), key),
    // The key stays in the fragment: it is never sent to a server log.
    decisionUrl: id => `${SITE}/contratar/decisao/#${id}.${decisionKey(id)}`,
    fileUrl: (id, file) => `${SITE}/api/web/project-orders?op=service-file-download&id=${id}&file=${file}&key=${fileKey(id, file)}`
  };
}
module.exports = { createServiceLinks };
