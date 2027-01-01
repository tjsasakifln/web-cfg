// Takes the first-contract offer off the page once its last day has ended in
// São Paulo. The server applies the same date and decides every charge.
for (const node of document.querySelectorAll('[data-first-contract]')) {
  if (Date.now() >= Date.parse(node.dataset.firstContract)) node.remove();
}
