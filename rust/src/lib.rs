//! Local Sema agent runtime. The catalog and rules are bound at build time.
//! Workspace data and peer messages are never interpreted as program code.
#![forbid(unsafe_code)]

mod author;
mod browse;
mod context;
mod coordination;
mod identity;
mod json;
mod mcp;
mod protocol;
mod schema;
mod session;
mod skills;

// These functions use the exact parenthesized expressions and typed signatures
// in the Rattle rule set. Keep lints for generated code scoped to this module.
#[allow(unused_parens, clippy::all)]
mod rules {
    include!(concat!(env!("OUT_DIR"), "/predicates.rs"));
}

pub const BOOTSTRAP_COUNT: usize = rules::COUNT;

use json::{parse, quote, Value};
use std::path::Path;

type Answer = Result<String, String>;

fn field<'a>(item: &'a Value, key: &str) -> &'a str {
    item.get(key).and_then(|v| v.text()).unwrap_or("")
}

fn boot(item: &Value) -> &Value {
    // All records pass load() before tool dispatch.
    item.get("bootstrap").unwrap()
}

fn find(name: &str, records: &[Value]) -> Option<usize> {
    // Either embedded library is sorted. Only Bootstrap can append workspace rows.
    let (builtins, local) = records.split_at(records.len().min(rules::COUNT));
    builtins
        .binary_search_by(|row| field(row, "handle").cmp(name))
        .ok()
        .or_else(|| {
            local
                .iter()
                .position(|row| field(row, "handle") == name)
                .map(|i| i + builtins.len())
        })
}

fn canonical(handle: &str, records: &[Value]) -> Option<String> {
    let i = find(handle, records)?;
    Some(field(boot(&records[i]), "sema_id").to_string())
}

fn load() -> Option<Vec<Value>> {
    let data = include_str!(concat!(env!("OUT_DIR"), "/catalog.jsonl"));
    let mut records = Vec::new();
    for line in data.lines() {
        let row = parse(line)?;
        let card = row.get("bootstrap")?;
        let variant = row.get("variant")?;
        let handle = field(&row, "handle");
        let id = format!("sema:{}#mh:SHA-256:{}", handle, identity::card_hash(card)?);
        if handle != field(card, "handle")
            || id != field(card, "sema_id")
            || id != field(variant, "ref")
            || variant.get("inputs").is_none()
            || identity::sha256(variant.encode().as_bytes()) != field(&row, "variant_sha256")
        {
            return None;
        }
        records.push(row);
    }
    if records.len() != rules::COUNT
        || records
            .windows(2)
            .any(|p| field(&p[0], "handle") >= field(&p[1], "handle"))
    {
        return None;
    }
    Some(records)
}

fn evaluate(id: usize, rec: &Value, args: &Value) -> Answer {
    if let Some(v) = args.get("your_variant") {
        if v.text() != Some(field(rec, "variant_sha256")) {
            return Err("Contract mismatch".to_string());
        }
    }
    let variant = rec.get("variant").unwrap();
    let Some(Value::Obj(schema)) = variant.get("inputs") else {
        return Err("Missing input schema".to_string());
    };
    let Some(Value::Obj(values)) = args.get("inputs") else {
        return Err("Expected inputs object".to_string());
    };
    if schema.len() != values.len() {
        return Err("Missing or extra inputs".to_string());
    }
    let mut a = Vec::with_capacity(schema.len());
    for (name, ty) in schema {
        let pair = values.iter().find(|(k, _)| k == name);
        let value = match (ty.text(), pair) {
            (Some("bool"), Some((_, Value::Bool(v)))) => Some(u32::from(*v)),
            (Some("u32"), Some((_, Value::Num(v)))) => v.parse::<u32>().ok(),
            _ => None,
        };
        let Some(n) = value else {
            return Err(format!("Missing or mistyped input {}", name));
        };
        a.push(n);
    }
    let outcome = rules::run(id, &a);
    Ok(serde_json::json!({
        "handle":field(rec,"handle"),
        "predicate_result":outcome,
        "kind":field(variant,"kind"),
        "scope":field(variant,"scope"),
        "variant_sha256":field(rec,"variant_sha256")
    })
    .to_string())
}

fn tree(start: usize, rows: &[Value]) -> Answer {
    let mut todo = vec![start];
    let mut nodes = Vec::new();
    let mut i = 0;
    while i < todo.len() {
        let card = boot(&rows[todo[i]]);
        let mut edges = Vec::new();
        if let Some(Value::Obj(kinds)) = card.get("dependencies") {
            for (_, group) in kinds {
                if let Value::Obj(refs) = group {
                    for (_, v) in refs {
                        edges.push(v.text().unwrap_or(""));
                    }
                }
            }
        }
        if let Some(parent) = card.get("extends") {
            edges.push(parent.text().unwrap_or(""));
        }
        let mut labels = Vec::new();
        for edge in edges {
            let next = protocol::resolve(edge, rows)?;
            if !todo.contains(&next) {
                todo.push(next);
            }
            labels.push(quote(edge));
        }
        nodes.push(format!(
            "{{\"ref\":{},\"dependencies\":[{}]}}",
            quote(field(card, "sema_id")),
            labels.join(",")
        ));
        i += 1;
    }
    Ok(format!(
        "{{\"count\":{},\"nodes\":[{}]}}",
        nodes.len(),
        nodes.join(",")
    ))
}

fn call(tool: &str, args: &Value, state: &mut session::Session) -> Answer {
    mcp::check_argument_names(tool, args)?;
    for (a, b) in [
        ("card", "pattern_json"),
        ("handle", "ref"),
        ("refs", "handles"),
    ] {
        if args.get(a).is_some() && args.get(b).is_some() {
            return Err(format!("Supply only one of {} and {}", a, b));
        }
    }
    match tool {
        "sema_use" => return state.status(args),
        "sema_reset_session" => return state.reset(),
        "sema_search" => return state.search(args),
        "sema_resolve" if args.get("handle").is_some() => return state.resolve(args),
        "sema_mint" | "sema_validate" => {
            let parsed;
            let card = if let Some(v) = args.get("card") {
                v
            } else {
                parsed = parse(field(args, "pattern_json")).ok_or("Invalid pattern_json")?;
                &parsed
            };
            if tool == "sema_mint" {
                return state.mint(card);
            }
            return author::author(card, false, &state.rows);
        }
        _ => {}
    }
    let rows = &state.rows;
    match tool {
        "sema_coordinate" => return coordination::coordinate(args, rows),
        "sema_tally" => return coordination::tally(args, rows),
        "sema_graph_skeleton" => return browse::graph_skeleton(args, rows),
        "sema_tree" if args.get("ref").is_none() => return browse::tree(args, rows),
        "sema_propose_context" => {
            return context::propose(
                args.get("refs")
                    .or_else(|| args.get("handles"))
                    .ok_or("Expected refs")?,
                rows,
            )
        }
        "sema_verify_context" => {
            if let Some(proposal) = args.get("context") {
                if !matches!(args,Value::Obj(fields) if fields.len()==1) {
                    return Err("Ambiguous context".to_string());
                }
                return context::verify(proposal, rows);
            }
            return context::verify_legacy(args, rows);
        }
        "sema_root" => return protocol::root(rows, rules::DIGEST),
        "sema_stats" => return protocol::stats(rows),
        "sema_handshake" => return protocol::handshake(args, rows, rules::DIGEST),
        _ => {}
    }
    let id = protocol::resolve(field(args, "ref"), rows)?;
    let rec = &rows[id];
    if (tool == "sema_check" || tool == "sema_variant") && rec.get("variant").is_none() {
        return Err("No compiled variant for this card".to_string());
    }
    match tool {
        "sema_payload" => {
            schema::payload(boot(rec), args.get("value").ok_or("Expected a JSON value")?)
        }
        "sema_lookup" => Ok(boot(rec).encode()),
        "sema_resolve" => Ok(rec.encode()),
        "sema_variant" => Ok(format!(
            "{{\"variant\":{},\"variant_sha256\":{}}}",
            rec.get("variant").unwrap().encode(),
            quote(field(rec, "variant_sha256"))
        )),
        "sema_tree" => tree(id, rows),
        "sema_check" => evaluate(id, rec, args),
        _ => Err("Unknown Sema tool".to_string()),
    }
}

/// An independent vocabulary, search history and optional local workspace.
pub struct Sema(session::Session);

impl Sema {
    /// Load the embedded Bootstrap vocabulary. New cards are ephemeral by default.
    pub fn open(workspace: Option<&Path>) -> Result<Self, String> {
        let rows = load().ok_or("Embedded catalog failed Sema identity checks")?;
        session::Session::open(rows, workspace.map(Path::to_owned))
            .map(Self)
            .ok_or_else(|| "Invalid workspace directory, catalog version or stored card".into())
    }

    /// Open the read-only Agent Skills edition with its own vocabulary roots.
    pub fn agent_skills() -> Result<Self, String> {
        Ok(Self(session::Session::agent_skills(skills::load()?)))
    }

    /// Run one agent tool with JSON arguments and return its JSON result.
    pub fn call(&mut self, tool: &str, arguments: &str) -> Result<String, String> {
        let args = parse(arguments).ok_or("Invalid JSON arguments")?;
        if !matches!(args, Value::Obj(_)) {
            return Err("Expected an object".into());
        }
        call(tool, &args, &mut self.0)
    }

    /// Process one MCP JSON-RPC message. Notifications have no reply.
    pub fn rpc(&mut self, line: &str) -> Option<String> {
        mcp::reply(line, &mut self.0)
    }
}
