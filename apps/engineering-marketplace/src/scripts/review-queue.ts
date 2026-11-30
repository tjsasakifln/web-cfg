import type { ExecArgs } from '@medusajs/framework/types'
import { ContainerRegistrationKeys } from '@medusajs/framework/utils'

const { TERMS } = require('../../config/domain.cjs')

/** Private, read-only view for finding the next profiles to review. */
export default async function reviewQueue({ container }: ExecArgs) {
  const db: any = container.resolve(ContainerRegistrationKeys.PG_CONNECTION)
  const submittedAt = "metadata -> 'engineering_terms' ->> 'accepted_at'"
  const rows = await db('seller')
    .whereNull('deleted_at')
    .whereIn('status', ['pending_approval', 'open'])
    .whereRaw("jsonb_typeof(metadata -> 'engineering_profile') = 'object'")
    .whereRaw("metadata -> 'engineering_terms' ->> 'version' = ?", [TERMS])
    .whereRaw("(metadata -> 'engineering_verified') IS DISTINCT FROM 'true'::jsonb")
    .select('id as seller_id', db.raw(`${submittedAt} as submitted_at`), db.raw('count(*) over ()::int as pending_count'))
    .orderByRaw(`${submittedAt} asc nulls last, id asc`)
    .limit(100)

  const pending = rows.map(({ seller_id, submitted_at }: { seller_id: string; submitted_at: string | null }) => ({ seller_id, submitted_at }))
  // No name, registration, contact, bio, or evidence is written to stdout.
  console.log(`MARKETPLACE_REVIEW_QUEUE ${JSON.stringify({ pending_count: rows[0]?.pending_count ?? 0, pending })}`)
}
