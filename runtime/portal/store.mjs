import { mkdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { isPasswordHash } from "./security.mjs";

const require = createRequire(import.meta.url);
const ticketFields = `t.id, t.category, t.status, t.subject, t.opportunity_id AS opportunityId,
  t.client_id AS clientId, c.name AS clientName, t.updated_at AS updatedAt,
  t.max_message > CASE ? WHEN 'client' THEN t.read_client ELSE t.read_admin END AS unread`;
const docFields = `d.id, d.filename AS name, d.title, d.ticket_id AS ticketId, d.opportunity_id AS opportunityId,
  d.client_id AS clientId, c.name AS clientName, d.created_at AS createdAt, d.size`;
const clientFields = `id, username, name, email, email_verified_at AS emailVerifiedAt,
  drive_folder_id AS driveFolderId, drive_folder_name AS driveFolderName, features,
  disabled_at AS disabledAt, created_at AS createdAt, updated_at AS updatedAt, last_login_at AS lastLoginAt,
  password IS NOT NULL AS activated`;
// The first customer, migrated from the single-account portal.
export const legacyClientId = "extra";
export const legacyFeatures = Object.freeze({ control: true, intelligence: true });

const parseClient = (row) => row && {
  ...row,
  activated: Boolean(row.activated),
  features: JSON.parse(row.features || "{}"),
};

export function readPortalSetup(directory) {
  if (!directory) return {};
  try { return JSON.parse(readFileSync(join(directory, "setup.json"), "utf8")) ?? {}; }
  catch (error) {
    if (error.code === "ENOENT") return {};
    throw error;
  }
}

export function openPortalStore(directory) {
  const { DatabaseSync } = require("node:sqlite");
  mkdirSync(directory, { recursive: true, mode: 0o700 });
  const db = new DatabaseSync(join(directory, "portal.sqlite"));
  db.exec(`
    PRAGMA busy_timeout = 3000;
    PRAGMA journal_mode = WAL;
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS accounts (
      role TEXT PRIMARY KEY CHECK(role IN ('client','admin')), password TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS sessions (
      token TEXT PRIMARY KEY, role TEXT NOT NULL REFERENCES accounts(role), expires_at INTEGER NOT NULL
    );
    CREATE INDEX IF NOT EXISTS sessions_expiry ON sessions(expires_at);
    CREATE TABLE IF NOT EXISTS admin_reset (
      id INTEGER PRIMARY KEY CHECK(id = 1), token_hash TEXT NOT NULL, expires_at INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS tickets (
      id TEXT PRIMARY KEY, category TEXT NOT NULL, status TEXT NOT NULL, subject TEXT NOT NULL,
      opportunity_id TEXT, updated_at TEXT NOT NULL,
      max_message INTEGER NOT NULL DEFAULT 0, read_client INTEGER NOT NULL DEFAULT 0,
      read_admin INTEGER NOT NULL DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS messages (
      id INTEGER PRIMARY KEY, ticket_id TEXT NOT NULL REFERENCES tickets(id), role TEXT NOT NULL,
      body TEXT NOT NULL, created_at TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS messages_ticket ON messages(ticket_id, id);
    CREATE TABLE IF NOT EXISTS documents (
      id TEXT PRIMARY KEY, filename TEXT NOT NULL, title TEXT NOT NULL,
      ticket_id TEXT REFERENCES tickets(id), opportunity_id TEXT,
      created_at TEXT NOT NULL, size INTEGER NOT NULL, checksum TEXT NOT NULL, content BLOB NOT NULL
    );
    CREATE UNIQUE INDEX IF NOT EXISTS documents_dedup ON documents(checksum, filename, title,
      ifnull(ticket_id, ''), ifnull(opportunity_id, ''));
    CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS recovery_addresses (
      role TEXT PRIMARY KEY REFERENCES accounts(role), email TEXT NOT NULL, verified_at INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS recovery_links (
      token_hash TEXT PRIMARY KEY, role TEXT NOT NULL REFERENCES accounts(role),
      purpose TEXT NOT NULL CHECK(purpose IN ('verify', 'reset')), email TEXT NOT NULL,
      created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL,
      revoked INTEGER NOT NULL DEFAULT 0
    );
    CREATE INDEX IF NOT EXISTS recovery_links_rate ON recovery_links(role, purpose, created_at);

    CREATE TABLE IF NOT EXISTS clients (
      id TEXT PRIMARY KEY, username TEXT NOT NULL COLLATE NOCASE UNIQUE, name TEXT NOT NULL,
      email TEXT, email_verified_at INTEGER, drive_folder_id TEXT, drive_folder_name TEXT,
      password TEXT, must_change INTEGER NOT NULL DEFAULT 0, features TEXT NOT NULL DEFAULT '{}',
      disabled_at TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, last_login_at TEXT
    );
    CREATE TABLE IF NOT EXISTS portal_sessions (
      token TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('client','admin')),
      client_id TEXT REFERENCES clients(id), expires_at INTEGER NOT NULL,
      CHECK((role = 'client') = (client_id IS NOT NULL))
    );
    CREATE INDEX IF NOT EXISTS portal_sessions_expiry ON portal_sessions(expires_at);
    CREATE INDEX IF NOT EXISTS portal_sessions_client ON portal_sessions(client_id);
    CREATE TABLE IF NOT EXISTS client_links (
      token_hash TEXT PRIMARY KEY, client_id TEXT NOT NULL REFERENCES clients(id),
      purpose TEXT NOT NULL CHECK(purpose IN ('invite', 'verify', 'reset')), email TEXT NOT NULL,
      created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL, revoked INTEGER NOT NULL DEFAULT 0
    );
    CREATE INDEX IF NOT EXISTS client_links_rate ON client_links(client_id, purpose, created_at);
    CREATE TABLE IF NOT EXISTS audit_events (
      id INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL,
      client_id TEXT, detail TEXT
    );
    CREATE INDEX IF NOT EXISTS audit_events_client ON audit_events(client_id, id);
  `);

  const statement = (sql) => db.prepare(sql);
  const rows = (sql, ...args) => statement(sql).all(...args);
  const one = (sql, ...args) => statement(sql).get(...args);
  const write = (sql, ...args) => statement(sql).run(...args);

  function transaction(operation) {
    db.exec("BEGIN IMMEDIATE");
    try {
      const result = operation();
      db.exec("COMMIT");
      return result;
    } catch (error) {
      db.exec("ROLLBACK");
      throw error;
    }
  }

  // Additive migration from the single-client schema. Legacy tables stay in
  // place, so a previous release can still read them after a rollback.
  transaction(() => {
    const columns = (table) => rows(`PRAGMA table_info(${table})`).map((column) => column.name);
    if (!columns("tickets").includes("client_id")) db.exec("ALTER TABLE tickets ADD COLUMN client_id TEXT");
    if (!columns("documents").includes("client_id")) db.exec("ALTER TABLE documents ADD COLUMN client_id TEXT");
    db.exec(`CREATE INDEX IF NOT EXISTS tickets_client ON tickets(client_id, updated_at);
      CREATE INDEX IF NOT EXISTS documents_client ON documents(client_id, created_at)`);
    if (one("SELECT value FROM settings WHERE key = 'schema'")?.value >= "2") return;
    const legacy = one("SELECT password FROM accounts WHERE role = 'client'");
    // The previous portal could import documents before the customer's first
    // login. Scope those records even if only the bootstrap was configured.
    let legacyConfigured = Boolean(legacy);
    if (!legacyConfigured) {
      try { legacyConfigured = isPasswordHash(readPortalSetup(directory).client); }
      catch { /* An unreadable setup must not open customer access. */ }
    }
    if (legacyConfigured && !one("SELECT id FROM clients WHERE id = ?", legacyClientId)) {
      const recovery = one("SELECT email, verified_at FROM recovery_addresses WHERE role = 'client'");
      const now = new Date().toISOString();
      write(`INSERT INTO clients (id, username, name, email, email_verified_at, password, features, created_at, updated_at)
        VALUES (?, 'EXTRA', 'EXTRA', ?, ?, ?, ?, ?, ?)`, legacyClientId, recovery?.email ?? null,
      recovery?.verified_at ?? null, legacy?.password ?? null, JSON.stringify(legacyFeatures), now, now);
    }
    if (legacy) {
      write(`INSERT OR IGNORE INTO portal_sessions (token, role, client_id, expires_at)
        SELECT token, role, CASE role WHEN 'client' THEN ? END, expires_at FROM sessions WHERE expires_at > ?`,
      legacyClientId, Date.now());
    } else {
      write(`INSERT OR IGNORE INTO portal_sessions (token, role, client_id, expires_at)
        SELECT token, role, NULL, expires_at FROM sessions WHERE role = 'admin' AND expires_at > ?`, Date.now());
    }
    if (legacyConfigured) {
      write("UPDATE tickets SET client_id = ? WHERE client_id IS NULL", legacyClientId);
      write("UPDATE documents SET client_id = ? WHERE client_id IS NULL", legacyClientId);
    }
    write("INSERT INTO settings (key, value) VALUES ('schema', '2') ON CONFLICT DO UPDATE SET value = excluded.value");
  });

  function appendMessage(id, role, body, now) {
    const { lastInsertRowid } = write(
      "INSERT INTO messages (ticket_id, role, body, created_at) VALUES (?, ?, ?, ?)", id, role, body, now,
    );
    const readField = role === "client" ? "read_client" : "read_admin";
    write(`UPDATE tickets SET max_message = ?, ${readField} = ?, updated_at = ? WHERE id = ?`,
      lastInsertRowid, lastInsertRowid, now, id);
  }

  // The legacy account row mirrors the first client's password so a rollback
  // to the single-client release keeps the current credential.
  function storeClientPassword(clientId, hash) {
    write("UPDATE clients SET password = ?, must_change = 0, updated_at = ? WHERE id = ?",
      hash, new Date().toISOString(), clientId);
    if (clientId === legacyClientId) {
      write(`INSERT INTO accounts (role, password) VALUES ('client', ?)
        ON CONFLICT(role) DO UPDATE SET password = excluded.password`, hash);
    }
  }

  const clientPassword = (clientId) => one("SELECT password FROM clients WHERE id = ?", clientId)?.password ?? null;
  const validAdminReset = (tokenHash, now) => Boolean(one(
    "SELECT id FROM admin_reset WHERE id = 1 AND token_hash = ? AND expires_at > ?", tokenHash, now,
  ));

  return {
    close: () => db.close(),
    account: (role) => one("SELECT password FROM accounts WHERE role = ?", role),
    session: (token, now) => one(`SELECT s.role, s.client_id AS clientId FROM portal_sessions s
      LEFT JOIN clients c ON c.id = s.client_id
      WHERE s.token = ? AND s.expires_at > ? AND (s.role = 'admin' OR c.disabled_at IS NULL)`, token, now),
    adminLogin({ currentHash, newHash, token, now, expires }) {
      return transaction(() => {
        const account = one("SELECT password FROM accounts WHERE role = 'admin'");
        if ((account?.password ?? null) !== currentHash) return false;
        if (newHash) write("INSERT INTO accounts (role, password) VALUES ('admin', ?)", newHash);
        write("DELETE FROM portal_sessions WHERE expires_at <= ?", now);
        write("INSERT INTO portal_sessions (token, role, client_id, expires_at) VALUES (?, 'admin', NULL, ?)", token, expires);
        return true;
      });
    },
    issueAdminReset(tokenHash, now, expires) {
      return transaction(() => {
        write(`INSERT INTO admin_reset (id, token_hash, expires_at) VALUES (1, ?, ?)
          ON CONFLICT(id) DO UPDATE SET token_hash = excluded.token_hash, expires_at = excluded.expires_at`, tokenHash, expires);
        write("INSERT INTO audit_events (at, actor, action) VALUES (?, 'operator', 'admin_reset_issued')", new Date(now).toISOString());
      });
    },
    validAdminReset,
    consumeAdminReset(tokenHash, newHash, now) {
      return transaction(() => {
        if (!validAdminReset(tokenHash, now)) return false;
        write(`INSERT INTO accounts (role, password) VALUES ('admin', ?)
          ON CONFLICT(role) DO UPDATE SET password = excluded.password`, newHash);
        // Revoke sessions in both schemas so a rollback cannot revive them.
        write("DELETE FROM portal_sessions WHERE role = 'admin'");
        write("DELETE FROM sessions WHERE role = 'admin'");
        write("DELETE FROM admin_reset WHERE id = 1");
        write("INSERT INTO audit_events (at, actor, action) VALUES (?, 'admin', 'admin_reset_completed')", new Date(now).toISOString());
        return true;
      });
    },
    // initial is set when the first client logs in with the setup password.
    clientLogin({ clientId, currentHash, newHash, initial, token, now, expires }) {
      return transaction(() => {
        if (initial) {
          const pending = one("SELECT password, disabled_at, features FROM clients WHERE id = ?", clientId);
          if (pending && (pending.disabled_at || pending.password !== null || JSON.parse(pending.features).intelligence !== true)) return false;
          if (!pending) {
            const stamp = new Date(now).toISOString();
            write(`INSERT INTO clients (id, username, name, password, features, created_at, updated_at)
              VALUES (?, ?, ?, NULL, ?, ?, ?)`, clientId, initial.username, initial.name,
            JSON.stringify(initial.features), stamp, stamp);
          }
        } else {
          const client = one("SELECT password, disabled_at FROM clients WHERE id = ?", clientId);
          if (!client || client.disabled_at || client.password !== currentHash) return false;
        }
        if (newHash) storeClientPassword(clientId, newHash);
        write("UPDATE clients SET last_login_at = ? WHERE id = ?", new Date(now).toISOString(), clientId);
        write("DELETE FROM portal_sessions WHERE expires_at <= ?", now);
        write("INSERT INTO portal_sessions (token, role, client_id, expires_at) VALUES (?, 'client', ?, ?)",
          token, clientId, expires);
        return true;
      });
    },
    logout: (token) => write("DELETE FROM portal_sessions WHERE token = ?", token),

    clients: () => rows(`SELECT ${clientFields} FROM clients ORDER BY disabled_at IS NOT NULL, name COLLATE NOCASE`).map(parseClient),
    client: (id) => parseClient(one(`SELECT ${clientFields} FROM clients WHERE id = ?`, id)),
    clientCredential: (username) => one(`SELECT id, password, must_change AS mustChange, disabled_at AS disabledAt
      FROM clients WHERE username = ?`, username),
    clientPassword,
    clientsByRecoveryEmail: (email) => rows(`SELECT id, email FROM clients WHERE email = ? COLLATE NOCASE
      AND email_verified_at IS NOT NULL AND password IS NOT NULL AND disabled_at IS NULL ORDER BY id LIMIT 3`, email),
    createClient({ id, username, name, email, driveFolderId, driveFolderName, features, now }) {
      return transaction(() => {
        if (one("SELECT id FROM clients WHERE id = ? OR username = ?", id, username)) return false;
        write(`INSERT INTO clients (id, username, name, email, drive_folder_id, drive_folder_name, features, created_at, updated_at)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`, id, username, name, email, driveFolderId, driveFolderName,
        JSON.stringify(features), now, now);
        return true;
      });
    },
    updateClient(id, { name, email, driveFolderId, driveFolderName, disabled, now }) {
      return transaction(() => {
        const current = one("SELECT email, disabled_at FROM clients WHERE id = ?", id);
        if (!current) return false;
        if (name !== undefined) write("UPDATE clients SET name = ? WHERE id = ?", name, id);
        if (email !== undefined && email !== current.email) {
          // A changed address must be confirmed again before it can reset the password.
          write("UPDATE clients SET email = ?, email_verified_at = NULL WHERE id = ?", email, id);
          write("UPDATE client_links SET revoked = 1 WHERE client_id = ? AND purpose IN ('verify', 'reset')", id);
        }
        if (driveFolderId !== undefined) {
          write("UPDATE clients SET drive_folder_id = ?, drive_folder_name = ? WHERE id = ?", driveFolderId, driveFolderName, id);
        }
        if (disabled !== undefined && disabled !== Boolean(current.disabled_at)) {
          write("UPDATE clients SET disabled_at = ? WHERE id = ?", disabled ? now : null, id);
          if (disabled) {
            write("DELETE FROM portal_sessions WHERE client_id = ?", id);
            write("UPDATE client_links SET revoked = 1 WHERE client_id = ?", id);
          }
        }
        write("UPDATE clients SET updated_at = ? WHERE id = ?", now, id);
        return true;
      });
    },

    issueClientLink({ clientId, purpose, email, tokenHash, expectedPasswordHash, now, expires, windowMs, max, cooldownMs }) {
      return transaction(() => {
        const client = one("SELECT password, email, email_verified_at, disabled_at FROM clients WHERE id = ?", clientId);
        if (!client || client.disabled_at || client.password !== expectedPasswordHash) return false;
        if (purpose === "reset" && (!client.email_verified_at || client.email !== email)) return false;
        if (purpose === "invite" && client.password !== null) return false;
        write("DELETE FROM client_links WHERE created_at <= ? AND (revoked = 1 OR expires_at <= ?)", now - windowMs, now);
        const usage = one(`SELECT COUNT(*) AS count, MAX(created_at) AS latest FROM client_links
          WHERE client_id = ? AND purpose = ? AND created_at > ?`, clientId, purpose, now - windowMs);
        if (usage.count >= max || (usage.latest !== null && now - usage.latest < cooldownMs)) return false;
        if (purpose !== "reset") {
          write("UPDATE client_links SET revoked = 1 WHERE client_id = ? AND purpose = ?", clientId, purpose);
        }
        write(`INSERT INTO client_links (token_hash, client_id, purpose, email, created_at, expires_at)
          VALUES (?, ?, ?, ?, ?, ?)`, tokenHash, clientId, purpose, email, now, expires);
        return true;
      });
    },
    clientLink: (tokenHash, purpose, now) => one(`SELECT l.client_id AS clientId, l.email FROM client_links l
      JOIN clients c ON c.id = l.client_id
      WHERE l.token_hash = ? AND l.purpose = ? AND l.expires_at > ? AND l.revoked = 0 AND c.disabled_at IS NULL`,
    tokenHash, purpose, now),
    revokeClientLink: (tokenHash) => write("UPDATE client_links SET revoked = 1 WHERE token_hash = ?", tokenHash),
    // Credential replacement and link/session revocation share one transaction.
    // Links do not store a copy or fingerprint of account credentials.
    consumeClientLink({ tokenHash, purpose, now, expectedPasswordHash, newHash, session }) {
      return transaction(() => {
        const link = one(`SELECT client_id, email FROM client_links WHERE token_hash = ? AND purpose = ?
          AND expires_at > ? AND revoked = 0`, tokenHash, purpose, now);
        if (!link) return false;
        const client = one("SELECT password, email, email_verified_at, disabled_at FROM clients WHERE id = ?", link.client_id);
        if (!client || client.disabled_at || client.password !== expectedPasswordHash) return false;
        const stamp = new Date(now).toISOString();
        if (purpose === "reset") {
          if (!client.email_verified_at || client.email !== link.email) return false;
          storeClientPassword(link.client_id, newHash);
          write("DELETE FROM portal_sessions WHERE client_id = ?", link.client_id);
        } else if (purpose === "invite") {
          if (client.email !== link.email) return false;
          storeClientPassword(link.client_id, newHash);
          write("UPDATE clients SET email_verified_at = ?, last_login_at = ? WHERE id = ?", now, stamp, link.client_id);
          write("DELETE FROM portal_sessions WHERE client_id = ?", link.client_id);
          if (session) {
            write("INSERT INTO portal_sessions (token, role, client_id, expires_at) VALUES (?, 'client', ?, ?)",
              session.token, link.client_id, session.expires);
          }
        } else {
          write("UPDATE clients SET email = ?, email_verified_at = ?, updated_at = ? WHERE id = ?",
            link.email, now, stamp, link.client_id);
        }
        write("UPDATE client_links SET revoked = 1 WHERE client_id = ? AND purpose IN (?, 'reset')", link.client_id, purpose);
        return link.client_id;
      });
    },
    pendingInvite: (clientId, now) => one(`SELECT created_at AS createdAt, expires_at AS expiresAt FROM client_links
      WHERE client_id = ? AND purpose = 'invite' AND revoked = 0 AND expires_at > ? ORDER BY created_at DESC LIMIT 1`,
    clientId, now) || null,

    tickets: (role, clientId) => rows(`SELECT ${ticketFields} FROM tickets t LEFT JOIN clients c ON c.id = t.client_id
      WHERE ? IS NULL OR t.client_id = ? ORDER BY t.updated_at DESC, t.id`, role, clientId ?? null, clientId ?? null)
      .map((ticket) => ({ ...ticket, unread: Boolean(ticket.unread) })),
    ticket: (id) => one(`SELECT id, category, status, opportunity_id AS opportunityId, client_id AS clientId
      FROM tickets WHERE id = ?`, id),
    openTicket(id, role, markRead = true) {
      return transaction(() => {
        const ticket = one(`SELECT ${ticketFields} FROM tickets t LEFT JOIN clients c ON c.id = t.client_id WHERE t.id = ?`, role, id);
        if (!ticket) return null;
        if (markRead) {
          const readField = role === "client" ? "read_client" : "read_admin";
          write(`UPDATE tickets SET ${readField} = max_message WHERE id = ?`, id);
        }
        const messages = rows("SELECT role, body, created_at AS createdAt FROM messages WHERE ticket_id = ? ORDER BY id", id);
        return { ticket: { ...ticket, unread: markRead ? false : Boolean(ticket.unread) }, messages };
      });
    },
    createTicket(id, clientId, category, subject, body, opportunityId, now) {
      return transaction(() => {
        write(`INSERT INTO tickets (id, client_id, category, status, subject, opportunity_id, updated_at)
          VALUES (?, ?, ?, 'aberto', ?, ?, ?)`, id, clientId, category, subject, opportunityId, now);
        appendMessage(id, "client", body, now);
      });
    },
    addMessage: (...args) => transaction(() => appendMessage(...args)),
    updateTicket(id, category, status, now) {
      return write("UPDATE tickets SET category = ?, status = ?, updated_at = ? WHERE id = ?", category, status, now, id);
    },
    documents: (clientId) => rows(`SELECT ${docFields} FROM documents d LEFT JOIN clients c ON c.id = d.client_id
      WHERE ? IS NULL OR d.client_id = ? ORDER BY d.created_at DESC, d.id`, clientId ?? null, clientId ?? null),
    document: (id) => one("SELECT filename, size, content, client_id AS clientId FROM documents WHERE id = ?", id),
    addDocument({ id, clientId, filename, title, ticketId, opportunityId, now, checksum, content }) {
      return transaction(() => {
        const duplicate = one(`SELECT id FROM documents WHERE checksum = ? AND filename = ? AND title = ?
          AND ticket_id IS ? AND opportunity_id IS ? AND client_id IS ?`, checksum, filename, title, ticketId, opportunityId, clientId);
        if (duplicate) return duplicate.id;
        write(`INSERT INTO documents (id, client_id, filename, title, ticket_id, opportunity_id, created_at, size, checksum, content)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`, id, clientId, filename, title, ticketId, opportunityId, now,
        content.length, checksum, content);
        return id;
      });
    },
    audit: (actor, action, clientId, detail, now) => write(
      "INSERT INTO audit_events (at, actor, action, client_id, detail) VALUES (?, ?, ?, ?, ?)",
      now, actor, action, clientId, detail ? JSON.stringify(detail) : null,
    ),
    auditEvents: (clientId, limit = 20) => rows(`SELECT at, actor, action, detail FROM audit_events
      WHERE client_id = ? ORDER BY id DESC LIMIT ?`, clientId, limit)
      .map((event) => ({ ...event, detail: event.detail ? JSON.parse(event.detail) : null })),
    setting: (key) => one("SELECT value FROM settings WHERE key = ?", key)?.value || null,
    setSetting: (key, value) => write(`INSERT INTO settings (key, value) VALUES (?, ?)
      ON CONFLICT DO UPDATE SET value = excluded.value`, key, value),
  };
}
