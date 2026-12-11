import type { SubscriberArgs, SubscriberConfig } from '@medusajs/framework'
import { ContainerRegistrationKeys } from '@medusajs/framework/utils'
const { sendPasswordReset } = require('../../config/password-mail.cjs')

export default async function passwordReset({ event, container }: SubscriberArgs<any>) {
  try { await sendPasswordReset(event.data, process.env) }
  catch (error: any) {
    // Never rethrow: the event bus would log the failing job's private data.
    container.resolve(ContainerRegistrationKeys.LOGGER).error(/^password_mail_\w+$/.test(error?.message) ? error.message : 'password_mail_failed')
  }
}

export const config: SubscriberConfig = { event: 'auth.password_reset' }
