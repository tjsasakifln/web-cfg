// The runtime owns the current offer. Only publish a complete, purchasable
// monthly Pro offer. A member's existing subscription is a separate record.
export function monthlyProOffer(config) {
  if (config?.enabled !== true || config.sharedExportsEnabled !== true || config.exportsPaused !== false) return null;
  const pro = config.plans?.pro;
  return pro?.currency === 'BRL' && pro.frequency === 1 && pro.frequencyType === 'months'
    && pro.autoRenew === true && pro.creditValidity === 'paid-cycle'
    && Number.isSafeInteger(pro.amountCents) && pro.amountCents > 0
    && Number.isSafeInteger(pro.credits) && pro.credits > 0
    && typeof pro.id === 'string' && /^confenge-pro-monthly-v[1-9]\d*$/.test(pro.id)
    && typeof pro.termsVersion === 'string' && /^ferramentas-pro-v[1-9]\d*$/.test(pro.termsVersion)
    && typeof pro.termsHash === 'string' && /^[a-f0-9]{64}$/.test(pro.termsHash)
    && pro.termsUrl === '/termos-de-uso/#assinatura-ferramentas'
    ? pro : null;
}
