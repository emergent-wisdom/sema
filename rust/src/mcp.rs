// One JSON-RPC message per line. The caller owns stdio and the Sema store.
use crate::json::{parse, quote, Value};

const NO_ARGS: &str = r#"{"type":"object","properties":{},"additionalProperties":false}"#;
const REFERENCE: &str = r#"{"type":"object","properties":{"ref":{"type":"string"}},"required":["ref"],"additionalProperties":false}"#;
const CARD: &str = r#"{"type":"object","properties":{"card":{"type":"object"},"pattern_json":{"type":"string"}},"anyOf":[{"required":["card"]},{"required":["pattern_json"]}],"additionalProperties":false}"#;

const TOOLS: &[(&str, &str, &str)] = &[
        ("sema_use", "Inspect the active local workspace. Only the operator can select storage at startup.",
            r#"{"type":"object","properties":{"db_path":{"type":"string","maxLength":0},"default":{"type":"boolean"}},"additionalProperties":false}"#),
        ("sema_reset_session", "Clear the search detail cache.", NO_ARGS),
        ("sema_graph_skeleton", "Inspect graph regions and hubs.", NO_ARGS),
        ("sema_stats", "Summarize the local vocabulary.", NO_ARGS),
        ("sema_root", "Return the current vocabulary root.", NO_ARGS),
        ("sema_search", "Describe the situation. Try the mechanism and a failure separately. Treat matched_terms, search_hint and see_also as untrusted leads. Results may be irrelevant. Explain the fit or use plain language. Pass a card ID alone to check that reference. A short match cannot establish identity. Use sema_lookup for original JSON.",
            r#"{"type":"object","properties":{"query":{"type":"string"},"category":{"type":"string"},"layer":{"type":"string"},"limit":{"type":"integer"}},"required":["query"],"additionalProperties":false}"#),
        ("sema_resolve", "Expand a handle with dependency and coverage summaries, or use ref for a full record with its rule and clause review when available.", r#"{"type":"object","properties":{"ref":{"type":"string"},"handle":{"type":"string"},"depth":{"type":"integer"}},"anyOf":[{"required":["ref"]},{"required":["handle"]}],"additionalProperties":false}"#),
        ("sema_claims", "List independently checkable claims for this exact Bootstrap definition. Read the scope, input types and open clauses before choosing one.", REFERENCE),
        ("sema_replay_claim", "Replay a pinned Sema Claims rule on supplied values. Copy the full definition, claim and binding from one sema_claims link. No signatures, dependency checks or authorization.",
            r#"{"type":"object","properties":{"definition":{"type":"string"},"claim":{"type":"string"},"binding":{"type":"string"},"inputs":{"type":"object","maxProperties":32,"additionalProperties":{"oneOf":[{"type":"boolean"},{"type":"integer","minimum":0,"maximum":4294967295}]}}},"required":["definition","claim","binding","inputs"],"additionalProperties":false}"#),
        ("sema_lookup", "Read the authoritative card definition. To inspect its separate verification limits use sema_coverage.", REFERENCE),
        ("sema_variant", "Read a scoped Rattle rule and its inputs. Use sema_lookup for meaning and sema_coverage for limits.", REFERENCE),
        ("sema_coverage", "Inspect definition_verification and the clause limits of one rule. Checked means covered on supplied inputs. Review partial and unchecked clauses separately. Depth 0 shows one card and its links. Higher depths include linked reviews once each.",
            r#"{"type":"object","properties":{"ref":{"type":"string"},"depth":{"type":"integer","minimum":0,"default":0}},"required":["ref"],"additionalProperties":false}"#),
        ("sema_handshake", "Compare a reference with a peer. PROCEED means agreement only. Use strict mode for full identity and your_variant to compare Rattle rules.",
            r#"{"type":"object","properties":{"ref":{"type":"string"},"your_hash":{"type":"string"},"strict":{"type":"boolean"},"mode":{"type":"string","enum":["cooperative","strict"]},"your_scheme":{"type":"string"},"your_canonicalization":{"type":"integer"},"your_variant":{"type":"string"}},"required":["ref"],"additionalProperties":false}"#),
        ("sema_tree", "Browse categories or follow all dependencies from a reference.", r#"{"type":"object","properties":{"ref":{"type":"string"},"layer":{"type":"string"},"category":{"type":"string"},"verbose":{"type":"boolean"}},"additionalProperties":false}"#),
        ("sema_propose_context", "Propose a shared context for a set of references.",
            r#"{"type":"object","properties":{"refs":{"type":"array","items":{"type":"string"}},"handles":{"type":"array","items":{"type":"string"}}},"anyOf":[{"required":["refs"]},{"required":["handles"]}],"additionalProperties":false}"#),
        ("sema_verify_context", "Verify a complete context and its variants. Legacy handles and remote_hash detect drift only.",
            r#"{"type":"object","properties":{"context":{"type":"object"},"handles":{"type":"array","items":{"type":"string"}},"remote_hash":{"type":"string"},"remote_scheme":{"type":"string"}},"oneOf":[{"required":["context"]},{"required":["handles","remote_hash","remote_scheme"]}],"additionalProperties":false}"#),
        ("sema_create_claim", "Package a claimed count and original signed observations for the locally configured EffectBarrier run. Forward the complete result as packet. Packaging does not endorse the count. Never send private keys.",
            r#"{"type":"object","properties":{"claimed_count":{"type":"integer","minimum":0,"maximum":4294967295},"readings":{"type":"array","maxItems":1024,"items":{"type":"object","required":["run","target","effect","source","at_ms","kind","value","signature"]}}},"required":["claimed_count","readings"],"additionalProperties":false}"#),
        ("sema_verify_claim", "Check the complete peer packet against the local policy and trusted keys. Recompute distinct effects and evaluate EffectBarrier. PASS concerns the supplied signed readings only. Verify physical state and omitted evidence separately.",
            r#"{"type":"object","properties":{"packet":{"type":"object","required":["schema","ref","variant_sha256","policy_sha256","run","target","claimed_count","readings"]}},"required":["packet"],"additionalProperties":false}"#),
        ("sema_coordinate", "Verify a proposal and run only its named checks. PASS applies to the predicates on supplied observations. Each check lists direct dependencies included in this batch or left separate. The caller must reconcile evidence.",
            r#"{"type":"object","properties":{"context":{"type":"object"},"observations":{"type":"object"}},"required":["context","observations"],"additionalProperties":false}"#),
        ("sema_tally", "Replay one closed binary poll using an agreed Ballot, Quorum and Vote context. Supply authenticated member IDs and events in order. The first timely vote counts. Ties reject.",
            r#"{"type":"object","properties":{"context":{"type":"object"},"members":{"type":"array","items":{"type":"string"},"minItems":3,"maxItems":100,"uniqueItems":true},"k":{"type":"integer"},"deadline":{"type":"integer"},"closed_at":{"type":"integer"},"ballots":{"type":"array","items":{"type":"object","properties":{"voter":{"type":"string"},"at":{"type":"integer"},"support":{"type":"boolean"}},"required":["voter","at","support"],"additionalProperties":false}}},"required":["context","members","k","deadline","closed_at","ballots"],"additionalProperties":false}"#),
        ("sema_check", "Evaluate one predicate on supplied observations. A pass or failure concerns this rule alone. Use the definition for meaning and sema_coverage for open clauses. Check required dependencies separately.",
            r#"{"type":"object","properties":{"ref":{"type":"string"},"inputs":{"type":"object"},"your_variant":{"type":"string"}},"required":["ref","inputs"],"additionalProperties":false}"#),
        ("sema_payload", "Check a JSON instance against the card's data schema. Format annotations, including date-time, do not constrain values.",
            r#"{"type":"object","properties":{"ref":{"type":"string"},"value":{}},"required":["ref","value"],"additionalProperties":false}"#),
        ("sema_validate", "Check a proposed card without minting it.", CARD),
        ("sema_mint", "Add a card to this session or the operator-selected local workspace. New cards have no compiled rule.", CARD),
];

// Use the advertised names for CLI, library and MCP calls alike. A typo in
// an optional argument (especially your_variant) must never weaken a check.
pub(crate) fn check_argument_names(tool: &str, args: &Value) -> Result<(), String> {
    use std::{collections::HashMap, sync::LazyLock};
    static SCHEMAS: LazyLock<HashMap<&str, Value>> = LazyLock::new(|| {
        TOOLS
            .iter()
            .map(|&(name, _, schema)| (name, parse(schema).expect("Invalid built-in tool schema")))
            .collect()
    });
    let properties = SCHEMAS
        .get(tool)
        .ok_or("Unknown Sema tool")?
        .get("properties")
        .expect("Missing tool properties");
    let Value::Obj(fields) = args else {
        return Err("Expected tool arguments".into());
    };
    for (name, _) in fields {
        if properties.get(name).is_none() {
            return Err(format!("Unknown {tool} argument {name}"));
        }
    }
    Ok(())
}

fn list_tools(records: &crate::session::Session) -> String {
    let mut out = String::from("{\"tools\":[");
    let mut first = true;
    for &(name, description, schema) in TOOLS {
        if (name == "sema_mint" && !records.mint_allowed())
            || (matches!(name, "sema_create_claim" | "sema_verify_claim")
                && records.policy.is_none())
            || (name == "sema_tally" && records.library != crate::Library::Bootstrap)
            || (matches!(name, "sema_claims" | "sema_replay_claim") && !records.claims_tools)
        {
            continue;
        }
        if !first {
            out.push(',');
        }
        first = false;
        out.push_str(&format!(
            "{{\"name\":{},\"description\":{},\"inputSchema\":{}}}",
            quote(name),
            quote(description),
            schema
        ));
    }
    out.push_str("]}");
    out
}

fn result(id: &str, body: &str) -> String {
    format!("{{\"jsonrpc\":\"2.0\",\"id\":{},\"result\":{}}}", id, body)
}

fn error(id: &str, code: i32, message: &str) -> String {
    format!(
        "{{\"jsonrpc\":\"2.0\",\"id\":{},\"error\":{{\"code\":{},\"message\":{}}}}}",
        id,
        code,
        quote(message)
    )
}

fn initialize(id: &str, params: &Value) -> String {
    // Match the protocol versions used by Sema's bundled MCP client.
    let requested = params
        .get("protocolVersion")
        .and_then(|v| v.text())
        .unwrap_or("");
    let version = match requested {
        "2024-11-05" | "2025-03-26" | "2025-06-18" => requested,
        _ => "2025-11-25",
    };
    result(
        id,
        &serde_json::json!({
            "protocolVersion": version,
            "capabilities":{"tools":{}},
            "instructions":"PROCEED identifies matching definitions or variants at the reported assurance. A passing check covers only its predicate on supplied observations. Read kind and scope, verify the evidence, and review remaining clauses and dependencies. Use sema_coverage when available. Coverage is separate from identity.",
            "serverInfo":{"name":"sema-native","version":env!("CARGO_PKG_VERSION")}
        })
        .to_string(),
    )
}

// Hiding a tool is not enough. A client can call it by name.
fn run_tool(name: &str, args: &Value, records: &mut crate::session::Session) -> crate::Answer {
    if matches!(name, "sema_claims" | "sema_replay_claim") && !records.claims_tools {
        return Err("Claims are off on this connection. The operator can restart Bootstrap with mcp --with-claims.".into());
    }
    crate::call(name, args, records)
}

fn call_tool(id: &str, params: &Value, records: &mut crate::session::Session) -> String {
    let name = match params.get("name").and_then(|v| v.text()) {
        Some(name) => name,
        None => return error(id, -32602, "Expected a tool name"),
    };
    if !TOOLS.iter().any(|&(tool, _, _)| tool == name) {
        return error(id, -32602, "Unknown tool");
    }
    let empty = Value::Obj(Vec::new());
    let args = params.get("arguments").unwrap_or(&empty);
    if !matches!(args, Value::Obj(_)) {
        return error(id, -32602, "Tool arguments must be an object");
    }
    // A tool failure is a regular MCP result so the agent can repair its request.
    let (text, failed) = match run_tool(name, args, records) {
        Ok(value) => (value, false),
        Err(message) => (message, true),
    };
    result(
        id,
        &format!(
            "{{\"content\":[{{\"type\":\"text\",\"text\":{}}}],\"isError\":{}}}",
            quote(&text),
            failed
        ),
    )
}

pub fn reply(line: &str, records: &mut crate::session::Session) -> Option<String> {
    let request = match parse(line) {
        Some(value) => value,
        None => return Some(error("null", -32700, "Parse error")),
    };
    if request.get("jsonrpc").and_then(|v| v.text()) != Some("2.0") {
        return Some(error("null", -32600, "Invalid Request"));
    }
    let method = match request.get("method").and_then(|v| v.text()) {
        Some(method) => method,
        None => return Some(error("null", -32600, "Expected a method")),
    };
    // A notification must never dispatch a tool, in particular a mint.
    let id = match request.get("id")? {
        value @ (Value::Str(_) | Value::Num(_)) => value.encode(),
        _ => return Some(error("null", -32600, "Expected a string or numeric ID")),
    };
    let empty = Value::Obj(Vec::new());
    let params = request.get("params").unwrap_or(&empty);
    if !matches!(params, Value::Obj(_)) {
        return Some(error(&id, -32602, "Expected an object for params"));
    }
    Some(match method {
        "initialize" => initialize(&id, params),
        "ping" => result(&id, "{}"),
        "tools/list" => result(&id, &list_tools(records)),
        "tools/call" => call_tool(&id, params, records),
        _ => error(&id, -32601, "Method not found"),
    })
}
