"""Project authorized institutional chrome over the immutable factual snapshot."""
import hashlib
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AMENDMENT = ROOT / 'data/commercial/contract-analysis-presentation-amendment.v1.json'


def _replace_document_title(html: str, before: str, after: str) -> str | None:
    head, separator, body = html.partition('</head>')
    source_tag = f'<title>{escape(before, quote=False)}</title>'
    if not separator or head.count(source_tag) != 1:
        return None
    target_tag = f'<title>{escape(after, quote=False)}</title>'
    return head.replace(source_tag, target_tag, 1) + separator + body


def search_title_predecessor(html: str, approved_rendered_hash: str) -> str | None:
    """Undo the one documented title substitution for approval verification."""
    amendment = json.loads(AMENDMENT.read_text(encoding='utf-8'))['search_title']
    if amendment['approved_rendered_hash'] != approved_rendered_hash:
        return None
    if not (ROOT / amendment['authorization']).is_file():
        return None
    return _replace_document_title(html, amendment['after'], amendment['before'])


def project_approved_snapshot(snapshot: str) -> str:
    amendment = json.loads(AMENDMENT.read_text(encoding='utf-8'))
    normalized = snapshot.replace('\r\n', '\n')
    digest = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
    if digest != amendment['snapshot_sha256']:
        raise ValueError('institutional_projection_snapshot_mismatch')
    if not (ROOT / amendment['authorization']).is_file():
        raise ValueError('institutional_projection_authorization_missing')
    before = amendment['prefill_before']
    if normalized.count(before) != amendment['prefill_occurrences']:
        raise ValueError('institutional_projection_prefill_scope_mismatch')
    from scripts.site.shell_nav import load_brand, sync_text
    projected = sync_text(normalized, load_brand(), amendment['route'])
    projected = projected.replace(before, amendment['prefill_after'])
    search_title = amendment['search_title']
    if not (ROOT / search_title['authorization']).is_file():
        raise ValueError('search_title_projection_authorization_missing')
    titled = _replace_document_title(projected, search_title['before'], search_title['after'])
    if titled is None:
        raise ValueError('search_title_projection_scope_mismatch')
    projected = titled
    # DEC-B2G-20261129: an exact, inventory-backed 301 migration moves only the
    # href of a related link to its destination; the reviewed anchor stays.
    from scripts.editorial.render import _legacy_redirect_destinations

    for source, destination in _legacy_redirect_destinations().items():
        projected = projected.replace(f'href="{source}"', f'href="{destination}"')
    return projected
