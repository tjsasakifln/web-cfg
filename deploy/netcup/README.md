# Netcup atomic release (public production)

Status: `PRODUCTION_PUBLIC_RUNTIME / NETCUP_NGINX_NODE_V2`

This directory is the production release path for `confenge.com.br`. Public
traffic enters through the Cloudflare proxy (`Server: cloudflare`) and reaches
this VPS as the origin
(`X-Confenge-Host-Architecture-Version: confenge-nginx-node/v2`). The
authoritative record is `docs/architecture/RUNTIME-AUTHORITY.md`.

The apex A and `www` CNAME must remain **Proxied** in Cloudflare. DNS-only
delivery exposes the remote origin to every visitor and was proven to add
multi-second connection/TTFB variance from Brazil even while loopback nginx
answered in under 1 ms. The active `Public HTML edge cache` Cache Rule caches
only GET/HEAD directory-style public pages for 5 minutes. It excludes `/ops/`,
`/intranet/`, `/.netlify/` and `/api/`; health/runtime JSON also stays dynamic
because those paths do not end in `/`. Browser caching still follows the origin
headers, so an edge purge is not required to clear a visitor's browser. A
release can remain visible at an edge for at most the five-minute TTL.

Every successful push to `main` now runs the full release chain automatically:
site gates, immutable package, stage verification and atomic promotion. Manual
`package_only`, `stage_verify` and `promote` dispatches remain available for
diagnosis and recovery, and require the exact observed `main` SHA to prevent a
moving-branch race.

A release takes about two hours, so `main` may advance while it runs. That no
longer discards it: `promotion_order.py` promotes a qualified release that is
still in the history of `main`, descends from the live release and contains
nothing new that `main` has reverted. The newest merge waits in the queue and
follows with its own release; intermediate merges in the queue are superseded
by it. To stop a release that is already running, cancel its run or revert the
change on `main`.

Stage (`stage_verify`) still does not swap `current`. Promotion remains behind
the GitHub environment `netcup-production` and
`NETCUP_CUTOVER_AUTHORIZED=CONFENGE_NETCUP_CUTOVER_APPROVED`. This README does
not create that variable, does not change DNS, and does not dispatch a release.

## Decision and operating evidence

- Decision: `EXECUTE_NOW` (P0).
- Executive front: INBOUND ENGINE / SCALE-SUNSET.
- Leverage: automation and trust.
- Time to evidence: a matching fixture of the runtime-authority gate plus
  read-only live identity (`build-info` SHA versus `origin/main`).
- Visitor job: receive the approved CONFENGE public artifact from the host that
  already serves production.
- Acquisition/conversion hypothesis: release integrity removes deployment
  drift and makes conversion availability recoverable without a second public
  host.
- Data owner/contract: unchanged. `extra-cli` remains the SELECT-only fact and
  provenance owner; Warmbly remains the commercial-action owner.
- Analytics: none added; evidence contains SHA, artifact hash, CI URL and
  operation status, never lead PII.
- After 100 repetitions: packaging, verification, evidence and rollback stay
  constant-time; the system gains a release history instead of 100 manual
  deployment procedures.
- ADR affected: ADR-STRAT-002 remains the canonical-surface decision;
  RUNTIME-AUTHORITY records Cloudflare as the public edge and nginx/Netcup as
  the production origin.
- Rollback: atomic `current` symlink restoration via the verified bundle's
  `run_bundle_control.py --operation rollback --rollback-target <PREVIOUS_SHA>`.
  See `docs/ops/ROLLBACK.md`.

## Chain and invariants

```text
push to main (or exact-SHA manual dispatch)
  -> reusable site-ci gates and its single build
  -> _site + portable runtime + generated nginx contract named by FULL_SHA
  -> deterministic deploy tar + detached SHA-256 manifest
  -> GitHub build-provenance attestation
  -> SSH upload to /opt/confenge-web/incoming/.upload-FULL_SHA-RUN_ID-ATTEMPT
  -> checksum validation + atomic adoption as incoming/FULL_SHA
  -> verified bundle controller: --operation stage + --operation verify (no current change)
  -> explicit promote gate
  -> same bundle controller: --operation promote (predecessor-checked atomic current swap)
  -> /opt/confenge-web/evidence/deploy.ndjson
  -> same verified controller: --operation rollback --rollback-target PREVIOUS_SHA
```

`/.well-known/build-info.json` remains the static build identity.
`/.well-known/runtime-info.json` is the runtime identity and binds the same full
git SHA, public artifact SHA-256 and detached release-bundle SHA-256 plus the
runtime, storage and host-architecture contract versions. The deploy tarball's
SHA-256 is detached because a file cannot contain its own digest without a
circular hash.

The VPS never runs `npm`, builds the site, edits a release, changes DNS, or
touches any other vhost. Every release is a real directory at
`/opt/confenge-web/releases/<FULL_SHA>` containing `_site/`, runtime and handler
closure, release/file manifests, generated nginx snippets, contract versions
and stage/verify/promote/rollback scripts. Persistent records live in the
mode-0700 `/var/lib/confenge-web`; controls and evidence live outside releases.

## Post-promote runtime acceptance: what is measured, and where

After `--operation promote`, the workflow reconciles every served HTML byte
against the exact artifact and then runs Lighthouse **on the public origin**
(`scripts/site/runtime_lighthouse_acceptance.mjs` →
`scripts/site/run_lighthouse.mjs`). The edge sample is exactly: the public
home `/` measured three times (`--runs=3`; fewer than three home rows fails
the acceptance) plus at most one runtime route, the accepted opportunity
route selected from the live overlay (`/oportunidades/<slug>/`) when the
family is published, and none when it is withdrawn (then the withdrawal probe
`/oportunidades/pe-2026-000188-reforma-ubs-londrina-pr/` must answer 404/410
and the home alone is measured). No other route is sampled post-promote:
sitewide coverage is the lab run in `site-ci`. The same runner and the same evaluator
(`scripts/site/lighthouse_thresholds.mjs`) judge the lab run in `site-ci` and
the edge run here, with the same budgets read from
`data/site/design-system.json` (`performance_budget`), which may only tighten
the caps coded in `lighthouse_thresholds.mjs`.

Two measurements are deliberately made identical on both sides
(`scripts/site/lighthouse_payload.mjs`):

- **Content payload** = compressed bodies of every first-party response the
  page loads, re-fetched and counted on the wire. Lighthouse's
  `total-byte-weight` also counts response headers; on 2026-09-10 (run
  34501989732) the same artifact measured 153,642 transfer bytes in the lab and
  201,033 on the edge because a 5.3 KB CSP travelled on every asset. Headers are
  a host-contract concern: the generated nginx contract now sends document-only
  headers (CSP, X-Frame-Options, Permissions-Policy, Referrer-Policy) only to
  `text/html`, and `validate-nginx.mjs` fails when a non-document response of
  the home's critical set exceeds 1 KiB of headers.
- **LCP** = the artifact's render path under the simulated mobile network. On
  the edge the simulation also contains the OBSERVED origin latency of the run
  (`network-server-latency`: runner → edge → origin, tens of milliseconds);
  that term is recorded as `lcp_network_allowance_ms` on the row, capped at
  250 ms and zero when not measured. `metrics.timeToFirstByte` is never used:
  it is Lantern's simulated TTFB (~450 ms) and is identical in the lab. The
  budget number never moves; the allowance is evidence, visible in
  `netcup-runtime-acceptance-<sha>-<run_attempt>` and recomputable from the raw
  report. Reruns retain a separate artifact for every attempt.
- **Qualification of a rerun**: each `qualify` attempt stores its own
  `netcup-qualification-<sha>-<run_attempt>`, and `promote` downloads the exact
  id exposed by the latest `qualify`. Repeating only `promote` reuses that id.
  Selecting by a shared name is unsafe: `download-artifact` keeps the highest id
  per name, and ids do not follow creation order (run 52396134527).
- **Infrastructure failures are not measurements**: when the browser or its
  debugging session dies before a result exists (Lighthouse's own asynchronous
  `Protocol error … Session with given id not found`, run 34532136335, killed
  the runner after the first edge run had passed every budget), the attempt is
  repeated with a fresh browser, at most three times, and logged. A recorded
  row is never replaced, and on the edge a measured result is never re-sampled.
- **Isolated low performance score (lab only, 2026-12-28)**: an ordinary page
  whose single run scores below the floor is measured twice more and the median
  of the three rows must meet the same floor. All rows stay in the summary
  (`performance_confirmations` lists the pages), every other budget applies to
  each row, and beyond five such pages nothing else is confirmed and the run
  fails. Critical money routes keep three runs with the worst one deciding,
  except for LCP.
- **LCP of the critical routes (2026-12-30)**: the median of the three rows must
  meet the unchanged 2,000 ms budget, in the lab and for the home on the edge.
  Lantern alternates between two simulated values on an unchanged artifact: in
  the qualifications of `8e66505da` two routes gave 2,136 and 2,014 ms in one of
  three rows while the real paint of those rows was 59 and 135 ms. A route slow
  in two of three rows still fails, a missing or unmeasured row fails closed, and
  every row stays in the summary.
- **Protocol**: the runner's Chrome disables QUIC (`--disable-quic`). Lantern
  models multiplexing only for `h2`; an `h3` session is simulated as HTTP/1.1
  with a handshake per connection, which inflated the edge LCP by ~300 ms on
  Cloudflare. The edge is measured over HTTP/2, the protocol the simulator
  models; HTTP/3 visitors do at least as well.

## One-time host provisioning (do not run from a docs PR)

### Versioned controller execution (2026-09-09)

The canonical workflow now uses `run_bundle_control.py` for stage, verify and
promotion. It checks the three-file envelope, bundle checksum, internal payload
checksum and controller equality with the exact clean gated checkout. Pinned
SSH streams the controller into a Python bootstrap which verifies its digest
before compilation. The existing deploy account, sudo allowlist, runtime
launchers and order storage are unchanged. No controller installation on the
host is necessary. Automatic and manual workflow executions share a concurrency
group; promotion also compares the predecessor captured before stage under the
host deployment lock.

For rollback of a release published by this workflow, retain its three-file
bundle in `/opt/confenge-web/incoming/<CONTROLLER_SHA>` and use a clean checkout
of that controller SHA. Download those three files through pinned SSH if the
Actions artifact has expired, then invoke the same verified runner:

```sh
python3 deploy/netcup/run_bundle_control.py \
  --bundle-directory /absolute/local/bundle-directory \
  --sha <CONTROLLER_SHA> --operation rollback --rollback-target <PREVIOUS_SHA> \
  --target confenge-deploy@<PINNED_HOST> \
  --ssh-option=-o --ssh-option=BatchMode=yes \
  --ssh-option=-o --ssh-option=StrictHostKeyChecking=yes \
  --ssh-option=-i --ssh-option=/absolute/private/key-path
```

Use the pinned host-key file and port from the authorized release configuration.
The controller and bundle identities are recorded with release evidence. This
procedure survives the 30-day Actions retention window and does not change or
remove persistent requests. The historical root-owned commands below remain
provisioning references and legacy recovery tools; they are not evidence that
new repository controller fixes ran.

Review paths on the target first. The dedicated account owns release data, not
the root-owned control scripts:

```sh
sudo groupadd --system confenge-web
sudo useradd --system --gid confenge-web --home-dir /opt/confenge-web \
  --create-home --shell /bin/bash confenge-deploy
sudo install -d -o confenge-deploy -g confenge-web -m 0750 \
  /opt/confenge-web /opt/confenge-web/incoming /opt/confenge-web/releases \
  /opt/confenge-web/locks /opt/confenge-web/evidence \
  /opt/confenge-web/state /opt/confenge-web/shared
sudo install -d -o root -g root -m 0755 /opt/confenge-web/bin /opt/confenge-web/lib
sudo install -d -o confenge-deploy -g confenge-web -m 0700 /var/lib/confenge-web
sudo install -d -o root -g confenge-web -m 0750 /etc/confenge-web
sudo install -d -o confenge-deploy -g confenge-web -m 0700 /opt/confenge-web/.ssh
sudo install -o confenge-deploy -g confenge-web -m 0600 \
  /secure/confenge/netcup-deploy-key.pub /opt/confenge-web/.ssh/authorized_keys
sudo install -o root -g root -m 0755 deploy/netcup/bin/stage-release /opt/confenge-web/bin/stage-release
sudo install -o root -g root -m 0755 deploy/netcup/bin/verify-release /opt/confenge-web/bin/verify-release
sudo install -o root -g root -m 0755 deploy/netcup/bin/promote-release /opt/confenge-web/bin/promote-release
sudo install -o root -g root -m 0755 deploy/netcup/bin/rollback /opt/confenge-web/bin/rollback
sudo install -o root -g root -m 0755 deploy/netcup/bin/prune-releases /opt/confenge-web/bin/prune-releases
sudo install -o root -g root -m 0755 deploy/netcup/bin/run-runtime /opt/confenge-web/bin/run-runtime
sudo install -o root -g root -m 0755 deploy/netcup/bin/run-schedule /opt/confenge-web/bin/run-schedule
sudo install -o root -g root -m 0644 deploy/netcup/lib/release_control.py /opt/confenge-web/lib/release_control.py
sudo install -o root -g root -m 0644 deploy/netcup/lib/runtime_launcher.py /opt/confenge-web/lib/runtime_launcher.py
sudo install -o root -g root -m 0644 deploy/netcup/lib/schedule_gate.py /opt/confenge-web/lib/schedule_gate.py
sudo install -o root -g root -m 0644 deploy/netcup/runtime/confenge-web-runtime.service /etc/systemd/system/confenge-web-runtime.service
sudo install -o root -g confenge-web -m 0640 /secure/confenge/netcup-runtime.env /etc/confenge-web/runtime.env
sudo systemctl daemon-reload
sudo systemctl enable confenge-web-runtime.service
sudo touch /var/log/nginx/confenge-web-access.log /var/log/nginx/confenge-web-origin-access.log
sudo chown root:adm /var/log/nginx/confenge-web-access.log /var/log/nginx/confenge-web-origin-access.log
sudo chmod 0640 /var/log/nginx/confenge-web-access.log /var/log/nginx/confenge-web-origin-access.log
sudo install -o root -g root -m 0644 deploy/netcup/nginx/confenge-web-logrotate /etc/logrotate.d/confenge-web
# Retention timer stays disabled until schedule-cutover.json authorizes storage-retention.
sudo install -o root -g root -m 0644 deploy/netcup/schedules/confenge-web-retention.service /etc/systemd/system/confenge-web-retention.service
sudo install -o root -g root -m 0644 deploy/netcup/schedules/confenge-web-retention.timer /etc/systemd/system/confenge-web-retention.timer
sudo install -o root -g root -m 0644 deploy/netcup/schedules/confenge-web-retention-alert@.service /etc/systemd/system/confenge-web-retention-alert@.service
sudo systemctl daemon-reload
```

Before loading GitHub secrets, verify that sshd is listening on the configured
port, the dedicated key logs in as `confenge-deploy`, and that account can write
`/opt/confenge-web/incoming`. Do not put a root SSH key in GitHub Actions.

The control uses only nginx validation and a controlled reload. Reload is
mandatory after every promote, rollback and automatic restoration because
nginx parses the generated header/redirect/location includes at configuration
load time; swapping `current` alone changes the static root but not those parsed
policies:

```text
# /etc/sudoers.d/confenge-web-release (validate with visudo -cf)
confenge-deploy ALL=(root) NOPASSWD: /usr/sbin/nginx -t
confenge-deploy ALL=(root) NOPASSWD: /usr/bin/systemctl reload nginx
confenge-deploy ALL=(root) NOPASSWD: /usr/bin/systemctl restart confenge-web-runtime.service
```

The packaged `nginx/confenge-web-http.conf` and
`nginx/confenge-web-origin.conf` are loopback-only wrappers around five
immutable generated snippets. The public vhost
`nginx/confenge-web-public.conf` listens on 80/443 for
`confenge.com.br` and `www.confenge.com.br` and follows
`/opt/confenge-web/current`. Release commands never copy a hand-transcribed
`_headers`/`_redirects` contract into `/etc/nginx` and never edit or reload
unrelated vhosts.

Use a dedicated SSH key and pin the server host key after comparing its
fingerprint through an independent trusted channel. Never accept `ssh-keyscan`
output as trusted without that comparison.

## GitHub environments and secrets

Create environments and load values from protected local files so values do
not enter shell history. These are the exact commands; the referenced files are
not part of this repository:

```sh
gh api --method PUT repos/tjsasakifln/web-cfg/environments/netcup-stage \
  -F 'deployment_branch_policy[protected_branches]=true' \
  -F 'deployment_branch_policy[custom_branch_policies]=false'
gh api --method PUT repos/tjsasakifln/web-cfg/environments/netcup-production \
  -F 'deployment_branch_policy[protected_branches]=true' \
  -F 'deployment_branch_policy[custom_branch_policies]=false'

gh secret set NETCUP_DEPLOY_HOST --repo tjsasakifln/web-cfg --env netcup-stage < /secure/confenge/netcup-host.txt
gh secret set NETCUP_DEPLOY_USER --repo tjsasakifln/web-cfg --env netcup-stage < /secure/confenge/netcup-user.txt
gh secret set NETCUP_SSH_PRIVATE_KEY --repo tjsasakifln/web-cfg --env netcup-stage < /secure/confenge/netcup-deploy-key
gh secret set NETCUP_SSH_KNOWN_HOSTS --repo tjsasakifln/web-cfg --env netcup-stage < /secure/confenge/netcup-known-hosts
gh variable set NETCUP_DEPLOY_PORT --repo tjsasakifln/web-cfg --env netcup-stage --body 2222

gh secret set NETCUP_DEPLOY_HOST --repo tjsasakifln/web-cfg --env netcup-production < /secure/confenge/netcup-host.txt
gh secret set NETCUP_DEPLOY_USER --repo tjsasakifln/web-cfg --env netcup-production < /secure/confenge/netcup-user.txt
gh secret set NETCUP_SSH_PRIVATE_KEY --repo tjsasakifln/web-cfg --env netcup-production < /secure/confenge/netcup-deploy-key
gh secret set NETCUP_SSH_KNOWN_HOSTS --repo tjsasakifln/web-cfg --env netcup-production < /secure/confenge/netcup-known-hosts
gh variable set NETCUP_DEPLOY_PORT --repo tjsasakifln/web-cfg --env netcup-production --body 2222
```

Restrict both environments to protected branches. With `main` protected by its
required checks, this lets the repository synchronize automatically without
granting a deploy credential to contributors or agents. Adding an environment
reviewer intentionally changes the flow from automatic to approval-paused.

Promotion also stays behind a repository-owner kill switch. Only an authorized
operator may set:

```sh
gh variable set NETCUP_CUTOVER_AUTHORIZED \
  --repo tjsasakifln/web-cfg \
  --env netcup-production \
  --body CONFENGE_NETCUP_CUTOVER_APPROVED
```

Interrupted rsync runs remain outside the immutable SHA path. A successful
retry validates the exact three-file envelope and atomically adopts it as
`incoming/<FULL_SHA>`; a divergent pre-existing envelope is refused.

Absent secrets produce a named failure. The workflow has no password, key,
known-host or hostname fallback and never uses `StrictHostKeyChecking=no`.

## Operation

Safe runs that do not swap public `current`:

```sh
sha=$(gh api repos/tjsasakifln/web-cfg/git/ref/heads/main --jq .object.sha)
gh workflow run netcup-release.yml --repo tjsasakifln/web-cfg --ref main -f operation=package_only -f expected_sha="$sha"
gh workflow run netcup-release.yml --repo tjsasakifln/web-cfg --ref main -f operation=stage_verify -f expected_sha="$sha"
```

`stage_verify` uploads and validates but does not modify `current`; therefore it
cannot change production traffic. An authorized dispatch may choose
`operation=promote` with the same `expected_sha`. Under normal operation no
dispatch is needed: a push to protected `main` promotes that event's exact SHA.
The workflow and host both serialize deploys.

Host commands (full SHA only):

```text
# Historical provisioned commands only; new releases use the verified bundle
# runner documented above, including for rollback.
/opt/confenge-web/bin/stage-release <FULL_SHA>
/opt/confenge-web/bin/verify-release <FULL_SHA>
CONFENGE_LOCAL_ORIGIN=http://127.0.0.1:8088 /opt/confenge-web/bin/promote-release <FULL_SHA>
CONFENGE_LOCAL_ORIGIN=http://127.0.0.1:8088 /opt/confenge-web/bin/rollback <FULL_SHA>
/opt/confenge-web/bin/prune-releases --keep 5
```

Promotion validates manifest, detached package checksum, internal file hashes,
public identity, generated host/runtime contracts, Node 22 inventory and a
candidate loopback server before swapping `current`. After the atomic swap it
restarts and validates the portable runtime identity, runs `nginx -t`, performs
the controlled nginx reload, and checks the
loopback live identity. Any failure restores the previous symlink, restarts the
previous runtime, reloads its generated contract and revalidates it. No promote
or rollback requires a manual nginx edit.

Cloudflare may retain public HTML for five minutes after `current` changes.
Before a distinct switch, the controller therefore adds to the candidate only
the predecessor's missing content-addressed files below `_site/assets/`. Every
retained path and digest must occur in the predecessor's immutable package
ledger, must not overlap the candidate package, and is recorded in
`metadata/cache-transition-assets.json`. The overlay is bounded to 512 files
and 64 MiB; mutable aliases and unhashed paths are never retained. A
source-proven `PREPARING` journal makes an interrupted copy retryable, while
only `READY` is valid release content.

Distinct switches are held for the five-minute HTML cache window. The only
early exception is the exact compensating rollback named by the `rollback`
link; it first installs the inverse asset overlay. Automatic restoration does
the same before moving `current` back, so HTML briefly cached from a failed
candidate still resolves its immutable assets. A third release remains blocked
until the transition window closes. This mechanism does not purge Cloudflare,
change cache rules, or weaken artifact and rollback verification.

Before the three public Lighthouse samples, post-promote acceptance polls the
plain canonical home until its bytes equal the qualified `_site/index.html`
SHA-256, with per-request timeout and a fail-closed five-minute deadline. The
barrier does not replace, rewrite or discard any measured Lighthouse result.

Verify the GitHub attestation after downloading a release candidate:

```sh
gh attestation verify confenge-web-<FULL_SHA>.tar.gz --repo tjsasakifln/web-cfg
sha256sum --check confenge-web-<FULL_SHA>.tar.gz.sha256
```

Evidence is append-only at `/opt/confenge-web/evidence/deploy.ndjson`. Keep the
GitHub run URL, attestation and the final `PROMOTED` or `ROLLED_BACK` record in
the change evidence.

Public verification must see `Server: cloudflare` together with
`X-Confenge-Host-Architecture-Version: confenge-nginx-node/v2`. The first proves
the edge is not bypassed; the second proves the response still came from the
declared Netcup origin. `cf-cache-status: HIT` is expected for a warmed public
HTML URL, while operational and runtime endpoints must remain `DYNAMIC`.

## Schedules

The package carries disabled-by-default systemd templates and a schedule
contract. Packaging does not install a unit, create a cron entry, enable a
timer, or create `shared/schedule-cutover.json`.

Production HTTP is `confenge-web-runtime.service`. RevOps jobs that already hit
live HTTPS (`revops-scheduled.yml`) remain the operational GitHub scheduler.

The leftover Netlify scheduled function declared in `netlify.toml` is not the
public production plane. Do not enable the host timer while that leftover
executor cannot be proven disabled:

```sh
test ! -e /opt/confenge-web/shared/schedule-cutover.json
systemctl is-enabled confenge-web-search-observation.timer 2>&1 | grep -Eq 'disabled|not-found'
```

Only an authorized later change may first disable and verify the corresponding
leftover Netlify schedule, install the reviewed units from the promoted runtime,
and create a reviewed JSON gate that binds the current full SHA, the specific
job and evidence `legacy_executor.netlify_search_observation_disabled=true`.
Only then may it run:

```sh
sudo systemctl enable --now confenge-web-search-observation.timer
```

If the leftover scheduler cannot be proven disabled, stop: the activation gate
must remain absent. This is the explicit proof against double execution.

## Rollback and pruning

Rollback targets an existing, fully verified SHA and uses the same candidate
smoke, atomic swap, nginx validation and live identity check as promotion. A
failed rollback restores the link it found. `prune-releases --keep 5` preserves
`current`, `rollback` and five additional newest releases; it never removes the
current release during deploy. Incoming packages and persistent data are not
pruned by this command; the two host retention jobs below handle disk space.
Lead recovery is documented in `docs/ops/ROLLBACK.md`.

## Host retention jobs

Every deploy leaves a verified three-file bundle (~1.1 GB) in
`/opt/confenge-web/incoming/<FULL_SHA>` and an extracted tree in
`/opt/confenge-web/releases/<FULL_SHA>`. Both live on the filesystem that also
holds `/var/lib/postgresql`. Between 2026-11-23 and 2026-11-25 unpruned bundles
pushed free space below the 50 GiB floor of the `extra-cli` contract crawler,
and it stopped. Two root-owned jobs, kept in `retention/`, now keep that space
in check. They run as `confenge-deploy`, take the same `deploy_lock` as stage,
promote and rollback (a busy lock prints `deployment active; pruning deferred`
and the next run retries), and append evidence to `deploy.ndjson`.

| Job | Schedule | Removes | Evidence event |
| --- | --- | --- | --- |
| `confenge-web-prune-extracted` | daily 03:40 America/Sao_Paulo | extracted trees (about 2 GiB each) beyond `current`, `rollback` and the three newest, only when the bundle in `incoming/` is intact and its digest still matches, so the tree can be restaged | `EXTRACTED_RELEASES_PRUNED` |
| `confenge-web-prune-incoming` | hourly | every bundle older than the ten newest; between the fifth and the tenth, the oldest while free space is below the target | `INCOMING_BUNDLES_PRUNED` |

`confenge-web-prune-incoming` policy (tested in
`tests/test_retention_prune_incoming.py`):

- Surplus: bundles older than the `--max-bundles` most recent (default 10) are
  always removed, whatever the free space. Only extracted releases are rollback
  targets, and their bundles are protected below. On 2026-12-03 the watermark
  alone had left 35 bundles (30 GiB) on the host because free space stayed just
  above the target.
- Watermark: among the remaining bundles it does nothing while the PostgreSQL
  filesystem has at least
  `--target-free-bytes` free (default 100 GiB: the 50 GiB crawler floor plus
  about 15 deploys of ~3.3 GB, bundle plus extracted tree). The value was a
  host-only drop-in (`60-confenge-headroom.conf`) until 2026-11-30; it is now
  the versioned default and the drop-in is removed. Below that it removes bundles
  from the oldest to the newest, by `release-manifest.json` arrival time. It
  checks free space again before each removal and stops as soon as the target
  is met.
- It never removes the bundle of `current` or `rollback`, of any release still
  extracted under `releases/` (`prune-extracted` needs those to verify its
  deletions), the `--keep-newest` most recent bundles (default 5), `.upload-*`
  staging uploads, symlinks, or anything not owned by `confenge-deploy`.
- If nothing else is eligible it logs a `shortfall_bytes` warning. Free space
  then has to come from somewhere else.
- After pruning, if free space is still below `--alarm-below-bytes` (default
  64 GiB, the crawler floor plus about one day of growth), it prints
  `{"alarm": "host_storage_headroom_low", ...}` and an `--apply` run exits 75,
  so the unit shows in `systemctl --failed` before the crawler stops. The cause
  is then outside the web bundles (PostgreSQL, extra-cli data, Docker).
- It refuses to run when `incoming/` is not on the PostgreSQL filesystem.

Two further signals reach GitHub, where failures are notified:

- **Deploy admission.** Before uploading, `netcup-release` streams
  `deploy/netcup/host_headroom.py` over the pinned SSH session. The upload is
  admitted only if free space stays at least 64 GiB + 3 × bundle size. If not,
  it runs `confenge-web-prune-incoming` once with that target; if space is still
  short the release stops with `NETCUP_RELEASE_BLOCKED` before sending a byte.
  A web deploy can therefore no longer be what pushes the crawler below its floor.
- **News diagnosis.** `deploy/contract-news/run.py` adds `host_storage`
  (`ok`, `low`, `below_crawler_floor`, byte counts only) to every result, also
  on error. The `Contract news publication` workflow annotates `low` as a
  warning and `below_crawler_floor` as an error, so `stale_or_invalid_radar_clock`
  is traced to its usual cause without logging in to the host.

Retention therefore keeps every rollback target that is still extracted. A
release whose tree and bundle are both gone has to be rebuilt from its commit.

Installation (root, from a reviewed checkout; the scripts import
`/opt/confenge-web/lib/release_control.py`, which must already be installed):

```sh
sudo install -o root -g root -m 0755 deploy/netcup/retention/confenge-web-prune-extracted /usr/local/libexec/confenge-web-prune-extracted
sudo install -o root -g root -m 0755 deploy/netcup/retention/confenge-web-prune-incoming /usr/local/libexec/confenge-web-prune-incoming
for unit in confenge-web-prune-extracted.service confenge-web-prune-extracted.timer \
            confenge-web-prune-incoming.service confenge-web-prune-incoming.timer; do
  sudo install -o root -g root -m 0644 "deploy/netcup/retention/$unit" "/etc/systemd/system/$unit"
done
sudo systemctl daemon-reload
# Dry run first: prints the plan as JSON and removes nothing.
sudo -u confenge-deploy /usr/local/libexec/confenge-web-prune-incoming
sudo -u confenge-deploy /usr/local/libexec/confenge-web-prune-extracted
sudo systemctl enable --now confenge-web-prune-extracted.timer confenge-web-prune-incoming.timer
```

The host runs whatever was last installed: a change to `retention/` takes
effect only after the `install` commands above are repeated (the versions of
2026-11-25 and 2026-11-30 kept five extracted trees and twenty bundles). To
detect drift, compare the two listings:

```sh
(cd deploy/netcup/retention && sha256sum confenge-web-prune-*)
ssh netcup 'cd /usr/local/libexec && sha256sum confenge-web-prune-*; cd /etc/systemd/system && sha256sum confenge-web-prune-*'
```

To stop retention, run
`sudo systemctl disable --now confenge-web-prune-incoming.timer confenge-web-prune-extracted.timer`.
Nothing else depends on them. They are not part of the release package and a
deploy does not install or change them.
