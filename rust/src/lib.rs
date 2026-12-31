//! Local Sema agent runtime. The catalog and rules are bound at build time.
//! Workspace data and peer messages are never interpreted as program code.
#![forbid(unsafe_code)]

mod author;
mod browse;
mod catalog;
mod context;
mod coordination;
mod coverage;
mod evidence;
mod identity;
mod json;
mod mcp;
mod protocol;
mod schema;
mod session;

// These functions use the exact parenthesized expressions and typed signatures
// in the Rattle rule set. Keep lints for generated code scoped to this module.
#[allow(unused_parens, clippy::all)]
mod rules {
    pub mod bootstrap {
        include!(concat!(env!("OUT_DIR"), "/bootstrap.rs"));
    }
    pub mod agent_skills {
        include!(concat!(env!("OUT_DIR"), "/agent_skills.rs"));
    }
}

pub use catalog::Library;
pub use evidence::sign_reading;
pub const BOOTSTRAP_COUNT: usize = Library::Bootstrap.count();
pub const AGENT_SKILLS_COUNT: usize = Library::AgentSkills.count();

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
    let (builtins, local) =
        records.split_at(records.partition_point(|r| r.get("variant").is_some()));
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

fn evaluate(state: &session::Session, id: usize, args: &Value, batch: &[usize]) -> Answer {
    let rec = &state.rows[id];
    let variant = rec
        .get("variant")
        .ok_or("No compiled variant for this card")?;
    if let Some(v) = args.get("your_variant") {
        if v.text() != Some(field(rec, "variant_sha256")) {
            return Err("Contract mismatch".to_string());
        }
    }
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
    let outcome = state.library.run(id, &a);
    let coverage = &state.reviews.get(id).ok_or("Missing rule review")?.summary;
    let message = if outcome {
        "Only this predicate passed. Check the definition, evidence, relevant open clauses and required dependencies before acting."
    } else {
        "This predicate failed. It gives no clause verdicts. Hold actions requiring this check and review whether the rule fits the claim."
    };
    Ok(serde_json::json!({
        "handle":field(rec,"handle"),
        "predicate_result":outcome,
        "kind":field(variant,"kind"),
        "scope":field(variant,"scope"),
        "result_scope":"predicate_only",
        "ref":field(variant,"ref"),
        "definition_verification":coverage["definition_verification"],
        "message":message,
        "coverage":coverage,
        "direct_dependencies":coverage::direct(id, batch, &state.rows)?,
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
        let mut labels = Vec::new();
        for (_, _, edge) in coverage::links(card) {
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

fn claims() -> Result<&'static sema_claims::Library, String> {
    static CLAIMS: std::sync::OnceLock<Result<sema_claims::Library, String>> =
        std::sync::OnceLock::new();
    CLAIMS
        .get_or_init(sema_claims::Library::bundled)
        .as_ref()
        .map_err(Clone::clone)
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
        "sema_create_claim" | "sema_verify_claim" => return evidence::call(tool, args, state),
        "sema_claims" | "sema_replay_claim" if state.library != Library::Bootstrap => {
            return Err("Claims mappings require Bootstrap".into());
        }
        "sema_claims" => {
            let id = protocol::resolve(field(args, "ref"), rows)?;
            return claims()?
                .for_word(field(boot(&rows[id]), "sema_id"))
                .map(|v| v.to_string());
        }
        "sema_replay_claim" => {
            let reference = field(args, "definition");
            let id = protocol::resolve(reference, rows)?;
            if reference != field(boot(&rows[id]), "sema_id") {
                return Err("A full current definition ID is required".into());
            }
            return claims()?.check(&args.encode(), true).map(|v| v.to_string());
        }
        "sema_coordinate" => return coordination::coordinate(args, state),
        "sema_tally" if state.library != Library::Bootstrap => {
            return Err("Polls require the Bootstrap library".into())
        }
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
        "sema_root" => return protocol::root(rows, state.variant_digest()),
        "sema_stats" => return protocol::stats(rows),
        "sema_handshake" => return protocol::handshake(args, rows, state.variant_digest()),
        _ => {}
    }
    let id = protocol::resolve(field(args, "ref"), rows)?;
    let rec = &rows[id];
    match tool {
        "sema_payload" => {
            schema::payload(boot(rec), args.get("value").ok_or("Expected a JSON value")?)
        }
        "sema_lookup" => Ok(boot(rec).encode()),
        "sema_resolve" => coverage::resolve(id, state),
        "sema_coverage" => coverage::report(id, args, state),
        "sema_variant" => Ok(format!(
            "{{\"variant\":{},\"variant_sha256\":{}}}",
            rec.get("variant")
                .ok_or("No compiled variant for this card")?
                .encode(),
            quote(field(rec, "variant_sha256"))
        )),
        "sema_tree" => tree(id, rows),
        "sema_check" => evaluate(state, id, args, &[]),
        _ => Err("Unknown Sema tool".to_string()),
    }
}

/// An independent vocabulary, search history and optional local workspace.
pub struct Sema(session::Session);

impl Sema {
    /// Load the embedded Bootstrap vocabulary. New cards are ephemeral by default.
    pub fn open(workspace: Option<&Path>) -> Result<Self, String> {
        session::Session::open(Library::Bootstrap, workspace.map(Path::to_owned)).map(Self)
    }

    /// Open the read-only Agent Skills edition with its own vocabulary roots.
    pub fn agent_skills() -> Result<Self, String> {
        session::Session::open(Library::AgentSkills, None).map(Self)
    }

    /// Pin the operator's expected run and trusted sensor keys for this session.
    /// Callers must obtain the policy independently of the untrusted packet.
    pub fn with_evidence_policy(mut self, policy_json: &str) -> Result<Self, String> {
        if self.0.library != Library::Bootstrap {
            return Err("Evidence verification requires Bootstrap".into());
        }
        self.0.policy = Some(evidence::Policy::parse(policy_json)?);
        Ok(self)
    }

    /// Offer `sema_claims` and `sema_replay_claim` over MCP. No word needs a Claim,
    /// so a connection starts without them until its operator asks.
    pub fn with_claims_tools(mut self) -> Result<Self, String> {
        if self.0.library != Library::Bootstrap {
            return Err("Claims mappings require Bootstrap".into());
        }
        self.0.claims_tools = true;
        Ok(self)
    }

    /// Run one agent tool with JSON arguments and return its JSON result.
    /// For direct piping, verify_claim also accepts the raw create_claim output.
    pub fn call(&mut self, tool: &str, arguments: &str) -> Result<String, String> {
        let mut args = parse(arguments).ok_or("Invalid JSON arguments")?;
        if !matches!(args, Value::Obj(_)) {
            return Err("Expected an object".into());
        }
        if tool == "sema_verify_claim" && args.get("schema").is_some() {
            args = Value::Obj(vec![("packet".into(), args)]);
        }
        call(tool, &args, &mut self.0)
    }

    /// Process one MCP JSON-RPC message. Notifications have no reply.
    pub fn rpc(&mut self, line: &str) -> Option<String> {
        mcp::reply(line, &mut self.0)
    }
}
