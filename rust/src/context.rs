// Every peer recomputes both identities from its own catalog. The short root
// is for Sema compatibility. Full verification requires the entire root and
// the exact per-card Rattle variants. Neither mode authenticates the sender.
use crate::identity::{roots, sha256};
use crate::json::{quote, Value};

const ROOT_SCHEME: &str = "sema-catalog-v1";
const VARIANT_SCHEME: &str = "sema-rattle-context-v1";

fn halt(reason: &str) -> String {
    format!(
        "{{\"verdict\":\"HALT\",\"variant_checked\":false,\"reason\":{},\"root_scheme\":{}}}",
        quote(reason),
        quote(ROOT_SCHEME)
    )
}

pub(crate) fn lower_hex(hash: &str, width: usize) -> bool {
    if hash.len() != width {
        return false;
    }
    for &byte in hash.as_bytes() {
        if !byte.is_ascii_digit() && !(b'a'..=b'f').contains(&byte) {
            return false;
        }
    }
    true
}

fn build(refs: &Value, catalog: &[Value]) -> Result<Vec<(String, Value)>, String> {
    let Value::List(items) = refs else {
        return Err(halt("Expected an array of references"));
    };
    let mut resolved = Vec::new();
    let mut missing = Vec::new();
    for item in items {
        let Some(raw) = item.text() else {
            return Err(halt("Expected a string reference"));
        };
        let (handle, hash) = crate::protocol::split(raw);
        if crate::find(handle, catalog).is_none()
            && crate::protocol::older(handle, &hash, catalog).is_none()
        {
            missing.push(item.clone());
            continue;
        }
        let index = crate::protocol::resolve(raw, catalog).map_err(|why| halt(&why))?;
        let row = &catalog[index];
        let card = crate::boot(row);
        let id = crate::field(card, "sema_id");
        let stub = crate::field(card, "sema_stub");
        let prefix = format!("sema:{handle}#mh:SHA-256:");
        let Some(hash) = id.strip_prefix(&prefix) else {
            return Err(halt("Invalid context identity"));
        };
        if !lower_hex(hash, 64) || !lower_hex(stub, 4) || !hash.starts_with(stub) {
            return Err(halt("Invalid context digest"));
        }
        let Some(variant) = row.get("variant_sha256").and_then(Value::text) else {
            return Err(halt("No Rattle variant for pattern"));
        };
        if !lower_hex(variant, 64) {
            return Err(halt("Invalid Rattle variant digest"));
        }
        resolved.push((
            handle.to_string(),
            hash.to_string(),
            variant.to_string(),
            stub,
        ));
    }
    if !missing.is_empty() {
        return Err(format!("{{\"verdict\":\"HALT\",\"variant_checked\":false,\"reason\":\"Patterns not found\",\"missing\":{}}}",
                           Value::List(missing).encode()));
    }

    // Sort by handle bytes before constructing either representation.
    resolved.sort_unstable_by(|a, b| a.0.cmp(&b.0));
    let mut patterns = Vec::new();
    let mut entries = Vec::new();
    let mut pairs = Vec::new();
    for (handle, hash, variant, stub) in resolved {
        patterns.push(Value::Str(format!("{handle}#{stub}")));
        let id = format!("sema:{}#mh:SHA-256:{}", handle, hash);
        pairs.push(Value::List(vec![Value::Str(id), Value::Str(variant)]));
        entries.push((handle, hash));
    }
    let root = roots(&entries).1;
    if root.is_empty() {
        return Err(halt("Duplicate or invalid context binding"));
    }
    // Domain, zero byte, then compact JSON of sorted [sema_id, variant] pairs.
    // The empty set has a well-defined catalog root and an empty binding list.
    let bindings = Value::List(pairs);
    let framed = format!("{}\0{}", VARIANT_SCHEME, bindings.encode());
    Ok(vec![
        (
            "context_hash".to_string(),
            Value::Str(root[..8].to_string()),
        ),
        (
            "digest_kind".to_string(),
            Value::Str("truncated catalog Merkle root, 32 bits".to_string()),
        ),
        (
            "root_scheme".to_string(),
            Value::Str(ROOT_SCHEME.to_string()),
        ),
        ("patterns".to_string(), Value::List(patterns)),
        ("count".to_string(), Value::Num(entries.len().to_string())),
        ("catalog_root".to_string(), Value::Str(root)),
        ("canonicalization".to_string(), Value::Num("3".to_string())),
        (
            "variant_scheme".to_string(),
            Value::Str(VARIANT_SCHEME.to_string()),
        ),
        (
            "variant_hash".to_string(),
            Value::Str(sha256(framed.as_bytes())),
        ),
        ("bindings".to_string(), bindings),
    ])
}

pub fn propose(refs: &Value, catalog: &[Value]) -> Result<String, String> {
    Ok(match build(refs, catalog) {
        Ok(fields) => Value::Obj(fields).encode(),
        Err(stop) => stop,
    })
}

fn mismatch(local: &Value, peer: &Value) -> String {
    format!("{{\"verdict\":\"HALT\",\"variant_checked\":false,\"reason\":\"Context digest mismatch\",\"local_hash\":{},\"remote_hash\":{},\"root_scheme\":{}}}",
            local.encode(), peer.encode(), quote(ROOT_SCHEME))
}

// Python's three-argument protocol transmits only a 32-bit catalog prefix.
// Never fall back to this comparison after a full verification failure.
pub fn verify_legacy(args: &Value, catalog: &[Value]) -> Result<String, String> {
    let Value::Obj(fields) = args else {
        return Ok(halt("Expected legacy verification arguments"));
    };
    for (name, _) in fields {
        if !matches!(name.as_str(), "handles" | "remote_hash" | "remote_scheme") {
            return Ok(halt("Unexpected legacy verification field"));
        }
    }
    match args.get("remote_scheme").and_then(|v| v.text()) {
        None => return Ok(halt("ROOT SCHEME REQUIRED")),
        Some(ROOT_SCHEME) => (),
        _ => return Ok(halt("ROOT SCHEME MISMATCH")),
    }
    let Some(peer) = args.get("remote_hash") else {
        return Ok(halt("Missing remote_hash"));
    };
    if !lower_hex(peer.text().unwrap_or(""), 8) {
        return Ok(halt(
            "Expected eight lowercase hexadecimal digits for remote_hash",
        ));
    }
    let Some(handles) = args.get("handles") else {
        return Ok(halt("Missing handles"));
    };
    let mut local = match build(handles, catalog) {
        Ok(fields) => fields,
        Err(stop) => return Ok(stop),
    };
    let Some((_, hash)) = local.iter().find(|entry| entry.0 == "context_hash") else {
        return Ok(halt("Missing local context digest"));
    };
    if hash.text() != peer.text() {
        return Ok(mismatch(hash, peer));
    }
    local.retain(|entry| {
        matches!(
            entry.0.as_str(),
            "context_hash" | "digest_kind" | "root_scheme" | "patterns" | "count"
        )
    });
    local.push(("verdict".to_string(), Value::Str("PROCEED".to_string())));
    local.push(("assurance".to_string(), Value::Str("prefix".to_string())));
    local.push(("variant_checked".to_string(), Value::Bool(false)));
    local.push(("message".to_string(), Value::Str(
        "Drift check only. The 32-bit catalog prefix matches. Rattle variants remain unchecked.".to_string())));
    Ok(Value::Obj(local).encode())
}

pub fn verify(context: &Value, catalog: &[Value]) -> Result<String, String> {
    let Value::Obj(remote) = context else {
        return Ok(halt("Expected a context object"));
    };
    match context.get("root_scheme").and_then(|v| v.text()) {
        None => return Ok(halt("ROOT SCHEME REQUIRED")),
        Some(ROOT_SCHEME) => (),
        _ => return Ok(halt("ROOT SCHEME MISMATCH")),
    }
    let Some(refs) = context.get("patterns") else {
        return Ok(halt("Missing context patterns"));
    };
    let mut local = match build(refs, catalog) {
        Ok(fields) => fields,
        Err(stop) => return Ok(stop),
    };
    // Top-level key order is immaterial. Values are scalars or canonical
    // arrays, so exact JSON comparisons also check the types and pair order.
    for (name, value) in &local {
        let Some(peer) = context.get(name.as_str()) else {
            return Ok(halt(&format!("Missing field {}", name)));
        };
        if value.encode() != peer.encode() {
            if name == "context_hash" {
                return Ok(mismatch(value, peer));
            }
            return Ok(halt(&format!("Context mismatch in {}", name)));
        }
    }
    if remote.len() != local.len() {
        return Ok(halt("Unexpected context fields"));
    }
    local.push(("verdict".to_string(), Value::Str("PROCEED".to_string())));
    local.push(("assurance".to_string(), Value::Str("full_hash".to_string())));
    local.push(("variant_checked".to_string(), Value::Bool(true)));
    Ok(Value::Obj(local).encode())
}
