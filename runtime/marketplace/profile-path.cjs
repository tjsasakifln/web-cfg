'use strict';
// Public address of an approved profile. The suffix comes from the immutable
// seller id, so a renamed profile keeps resolving and two equal names differ.
const PROFILE_PREFIX = '/profissionais/perfil/';
function profileSlug(provider) {
  if (!/^sel_[a-zA-Z0-9]{8,116}$/.test(provider?.id || '')) return null;
  const name = String(provider.name || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').slice(0, 60).replace(/^-+|-+$/g, '');
  return `${name || 'profissional'}-${profileKey(provider.id)}`;
}
const profileKey = id => id.slice(-8).toLowerCase();
function profilePath(provider) {
  const slug = profileSlug(provider);
  return slug && `${PROFILE_PREFIX}${slug}/`;
}
module.exports = { PROFILE_PREFIX, profileKey, profilePath };
