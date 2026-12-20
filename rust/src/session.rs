// Per-process workspace. Only the operator can select an optional storage directory.
// Slot creation is exclusive. A competing writer must reload instead of overwriting.
use crate::json::{parse, quote, Value};
use crate::rules::{COUNT, DIGEST};
use crate::{author, boot, browse, field, find, Answer};
use std::io::Write;
use std::path::PathBuf;

pub struct Session {
    pub rows: Vec<Value>,
    seen: Vec<String>,
    directory: Option<PathBuf>,
    skills: bool,
}

pub fn mint_allowed() -> bool {
    match std::env::var("SEMA_DISABLE_MINT") {
        Ok(v) => !matches!(v.to_ascii_lowercase().as_str(), "true" | "1" | "yes"),
        Err(_) => true,
    }
}

impl Session {
    pub fn status(&self, args: &Value) -> Answer {
        if args.get("db_path").is_some() && args.get("db_path").and_then(|v| v.text()) != Some("") {
            return Err(
                "The operator selects storage with --workspace. SQLite switching is unavailable."
                    .to_string(),
            );
        }
        if let Some(value) = args.get("default") {
            if !matches!(value, Value::Bool(false))
                && (!matches!(value, Value::Bool(true))
                    || self.rows.len() != COUNT
                    || self.directory.is_some())
            {
                return Err(
                    "Start a fresh session without --workspace to use only Bootstrap".to_string(),
                );
            }
        }
        let compiled = if self.skills { 0 } else { COUNT };
        Ok(serde_json::json!({
            "source":if self.skills { "agent-skills" } else { "Bootstrap" },
            "total_patterns":self.rows.len(), "compiled":compiled,
            "uncompiled":self.rows.len()-compiled,"persistent":self.directory.is_some(),
            "mint_enabled":!self.skills && mint_allowed()
        })
        .to_string())
    }

    pub fn open(mut rows: Vec<Value>, directory: Option<PathBuf>) -> Option<Session> {
        if let Some(dir) = &directory {
            if dir.as_os_str().is_empty() || !std::fs::metadata(dir).ok()?.is_dir() {
                return None;
            }
            loop {
                let name = dir.join(format!("sema-{}.json", rows.len()));
                if !std::fs::exists(&name).ok()? {
                    break;
                }
                let s = std::fs::read_to_string(&name).ok()?;
                let record = parse(&s)?;
                let card = record.get("bootstrap")?;
                let handle = field(card, "handle");
                if field(&record, "base") != DIGEST
                    || find(handle, &rows).is_some()
                    || field(&record, "handle") != handle
                    || record.get("variant").is_some()
                    || record.get("variant_sha256").is_some()
                    || field(card, "sema_id").is_empty()
                    || field(card, "sema_ref").is_empty()
                    || field(card, "sema_stub").is_empty()
                {
                    return None;
                }
                author::author(card, false, &rows).ok()?;
                rows.push(record);
            }
        }
        Some(Session {
            rows,
            seen: Vec::new(),
            directory,
            skills: false,
        })
    }

    pub fn agent_skills(rows: Vec<Value>) -> Self {
        Self {
            rows,
            seen: Vec::new(),
            directory: None,
            skills: true,
        }
    }

    pub fn reset(&mut self) -> Answer {
        let n = self.seen.len();
        self.seen.clear();
        Ok(format!("{{\"reset\":true,\"patterns_cleared\":{}}}", n))
    }

    pub fn search(&mut self, args: &Value) -> Answer {
        let raw = browse::search(args, &self.rows)?;
        let items = match parse(&raw) {
            Some(Value::List(items)) => items,
            Some(v) => return Err(field(&v, "error").to_string()),
            None => return Err("Invalid search result".to_string()),
        };
        let mut results = Vec::new();
        let mut fresh = 0;
        for item in items {
            let key = field(&item, "sema_ref").to_string();
            let known = self.seen.contains(&key);
            if known || fresh >= 3 {
                let mut summary = Vec::new();
                for label in ["handle", "sema_ref", "gloss", "score", "layer", "category"] {
                    if known && (label == "layer" || label == "category") {
                        continue;
                    }
                    if let Some(v) = item.get(label) {
                        summary.push((label.to_string(), v.clone()));
                    }
                }
                let flag = if known { "_seen" } else { "_summary" };
                summary.push((flag.to_string(), Value::Bool(true)));
                results.push(Value::Obj(summary));
            } else {
                fresh += 1;
                self.seen.push(key);
                results.push(item);
            }
        }
        Ok(Value::List(results).encode())
    }

    pub fn resolve(&mut self, args: &Value) -> Answer {
        let raw = browse::resolve(args, &self.rows)?;
        if let Some(result) = parse(&raw) {
            if let Some(Value::Obj(items)) = result.get("patterns") {
                for (key, _) in items {
                    if let Some(i) = find(key, &self.rows) {
                        let key = field(boot(&self.rows[i]), "sema_ref").to_string();
                        if !self.seen.contains(&key) {
                            self.seen.push(key);
                        }
                    }
                }
            }
        }
        Ok(raw)
    }

    pub fn mint(&mut self, candidate: &Value) -> Answer {
        if self.skills || !mint_allowed() {
            return Err("Minting disabled".to_string());
        }
        let raw = author::author(candidate, true, &self.rows)?;
        let result = parse(&raw).ok_or("Malformed generated identity")?;
        let card = result.get("card").ok_or("Missing card")?;
        let name = field(card, "handle");
        if let Some(i) = find(name, &self.rows) {
            if field(boot(&self.rows[i]), "sema_id") != field(card, "sema_id") {
                return Err("Handle conflict. Give the new definition a new handle.".to_string());
            }
            return Ok(format!(
                "{{\"valid\":true,\"existing\":true,\"sema_id\":{},\"card\":{}}}",
                quote(field(card, "sema_id")),
                boot(&self.rows[i]).encode()
            ));
        }
        let row = Value::Obj(vec![
            ("handle".to_string(), Value::Str(name.to_string())),
            ("bootstrap".to_string(), card.clone()),
            ("base".to_string(), Value::Str(DIGEST.to_owned())),
        ]);
        if let Some(dir) = &self.directory {
            let path = dir.join(format!("sema-{}.json", self.rows.len()));
            let mut file = std::fs::OpenOptions::new().write(true).create_new(true).open(path)
                .map_err(|_| "Cannot create workspace slot. Check permissions or reload after another writer.")?;
            file.write_all(row.encode().as_bytes())
                .map_err(|_| "Incomplete workspace write")?;
            file.sync_all()
                .map_err(|_| "Could not sync workspace record")?;
        }
        self.rows.push(row);
        Ok(format!("{{\"valid\":true,\"existing\":false,\"persisted\":{},\"compiled\":false,\"sema_id\":{},\"card\":{}}}",
            self.directory.is_some(),quote(field(card,"sema_id")),card.encode()))
    }
}
