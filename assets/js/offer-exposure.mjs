// Counts an offer link as seen only after it stays at least half visible for
// one continuous second in a foreground tab. One event per link and page load,
// with the link identity only: no file, text, account or contact data.
const DWELL_MS = 1000;

export function observeOffers(root = document, track = (...args) => window.confengeTrack?.(...args)) {
  const links = [...root.querySelectorAll('[data-offer-exposure][data-cta-id]')];
  if (!links.length || typeof IntersectionObserver !== 'function') return null;
  const pending = new Map();
  const visible = new Set();
  const cancel = link => { clearTimeout(pending.get(link)); pending.delete(link); };
  const arm = link => {
    if (document.hidden || pending.has(link)) return;
    pending.set(link, setTimeout(() => {
      cancel(link); visible.delete(link); observer.unobserve(link);
      try {
        track('cta_view', {
          page_path: location.pathname,
          cta_id: link.dataset.ctaId,
          cta_position: link.dataset.ctaPosition,
          device_context: matchMedia('(max-width: 760px)').matches ? 'mobile' : 'desktop',
        });
      } catch { /* Measurement never interferes with the page. */ }
    }, DWELL_MS));
  };
  const observer = new IntersectionObserver(entries => {
    for (const { target, isIntersecting, intersectionRatio } of entries) {
      if (isIntersecting && intersectionRatio >= 0.5) { visible.add(target); arm(target); }
      else { visible.delete(target); cancel(target); }
    }
  }, { threshold: [0, 0.5] });
  links.forEach(link => observer.observe(link));
  document.addEventListener('visibilitychange', () => {
    for (const link of visible) if (document.hidden) cancel(link); else arm(link);
  });
  return observer;
}

observeOffers();
