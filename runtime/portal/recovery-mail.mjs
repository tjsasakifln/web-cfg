const messages = {
  verify: {
    subject: "Confirme seu e-mail de recuperação | CONFENGE",
    lead: () => ["Confirme este endereço para recuperar o acesso à Área do Cliente da CONFENGE."],
    validity: "O link vale por 30 minutos e só pode ser usado uma vez.",
  },
  reset: {
    subject: "Redefina sua senha | CONFENGE",
    lead: () => ["Use o link abaixo para criar uma nova senha da Área do Cliente da CONFENGE."],
    validity: "O link vale por 30 minutos e só pode ser usado uma vez.",
  },
  invite: {
    subject: "Seu acesso à Área do Cliente | CONFENGE",
    lead: ({ name, username }) => [
      `Olá${name ? ", " + name : ""}.`,
      "",
      "A CONFENGE preparou sua Área do Cliente. Nela você consulta e baixa os arquivos do seu atendimento e acompanha suas solicitações.",
      "",
      `Seu usuário: ${username}`,
      "Abra o link abaixo para criar sua senha e entrar:",
    ],
    validity: "O link vale por 7 dias e só pode ser usado uma vez.",
  },
};

export function createRecoveryMailer(env, fetchImpl = fetch) {
  const key = env.RESEND_API_KEY;
  if (!key) return null;
  const from = env.RESEND_FROM || "CONFENGE <ops@confenge.com.br>";
  return async ({ email, purpose, url, idempotencyKey, name, username }) => {
    const message = messages[purpose] || messages.reset;
    const text = [
      ...message.lead({ name, username }),
      "", url, "",
      message.validity,
      "Se você não solicitou esta ação, ignore este e-mail.",
    ].join("\n");
    const response = await fetchImpl("https://api.resend.com/emails", {
      method: "POST", signal: AbortSignal.timeout(6000),
      headers: {
        Authorization: "Bearer " + key, "Content-Type": "application/json",
        "Idempotency-Key": "portal-recovery/" + idempotencyKey,
      },
      body: JSON.stringify({ from, to: [email], subject: message.subject, text }),
    });
    const status = response.status;
    await response.body?.cancel();
    if (!response.ok) throw new Error("mail_http_" + status);
  };
}
