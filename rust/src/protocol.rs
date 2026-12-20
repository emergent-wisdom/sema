use crate::json::Value;
use crate::{boot, field, find, identity, Answer};
use serde_json::json;
use std::collections::{BTreeMap, HashSet};

pub(crate) fn split(reference: &str) -> (&str, String) {
    let (h, raw) = reference
        .trim()
        .split_once('#')
        .unwrap_or((reference.trim(), ""));
    let name = h.strip_prefix("sema:").unwrap_or(h);
    (name, normalize(raw))
}

fn normalize(raw: &str) -> String {
    let folded = raw.trim().to_ascii_lowercase();
    folded
        .strip_prefix("mh:sha-256:")
        .unwrap_or(&folded)
        .to_string()
}

fn hexref(card: &Value) -> &str {
    field(card, "sema_id")
        .split_once("#mh:SHA-256:")
        .map(|(_, h)| h)
        .unwrap_or("")
}

pub fn resolve(reference: &str, rows: &[Value]) -> Result<usize, String> {
    let (name, hash) = split(reference);
    let Some(i) = find(name, rows) else {
        return Err("Unknown pattern".to_string());
    };
    let card = boot(&rows[i]);
    if reference.contains('#')
        && (hash.is_empty() || (hash != hexref(card) && hash != field(card, "sema_stub")))
    {
        return Err("Reference does not match local card".to_string());
    }
    Ok(i)
}

fn roots(rows: &[Value]) -> Result<(String, String), String> {
    let mut bindings = Vec::new();
    for row in rows {
        bindings.push((
            field(row, "handle").to_string(),
            hexref(boot(row)).to_string(),
        ));
    }
    let (semantic, catalog) = identity::roots(&bindings);
    if semantic.is_empty() || catalog.is_empty() {
        return Err("Invalid root inputs".to_string());
    }
    Ok((semantic, catalog))
}

pub fn root(rows: &[Value], edition: &str) -> Answer {
    let (semantic, catalog) = roots(rows)?;
    let definitions: HashSet<_> = rows.iter().map(|row| hexref(boot(row))).collect();
    Ok(json!({
        "semantic_root":semantic, "semantic_root_scheme":"sema-semantic-set-v1",
        "catalog_root":catalog, "catalog_root_scheme":"sema-catalog-v1",
        "hash":semantic, "root_scheme":"sema-semantic-set-v1",
        "full_sema_id":format!("sema:vocab#mh:SHA-256:{semantic}"),
        "stub": &semantic[..16],
        "catalog_full_sema_id":format!("sema:catalog#mh:SHA-256:{catalog}"),
        "catalog_root_stub": &catalog[..16],
        "pattern_count":rows.len(), "definition_count":definitions.len(),
        "canonicalization":3,
        "variant_catalog_sha256":(rows.len()==crate::rules::COUNT).then_some(edition)
    })
    .to_string())
}

pub fn stats(rows: &[Value]) -> Answer {
    let mut layers = BTreeMap::new();
    let mut categories = BTreeMap::new();
    let mut kinds = BTreeMap::new();
    for row in rows {
        let card = boot(row);
        *layers.entry(field(card, "sema_layer")).or_insert(0usize) += 1;
        *categories
            .entry(field(card, "sema_category"))
            .or_insert(0usize) += 1;
        let kind = row
            .get("variant")
            .map_or("uncompiled", |v| field(v, "kind"));
        *kinds.entry(kind).or_insert(0usize) += 1;
    }
    Ok(json!({"total_patterns":rows.len(),"by_layer":layers,
              "by_category":categories,"by_kind":kinds})
    .to_string())
}

fn halt(reason: &str) -> Answer {
    Ok(json!({"verdict":"HALT","variant_checked":false,"reason":reason}).to_string())
}

pub fn handshake(args: &Value, rows: &[Value], edition: &str) -> Answer {
    let (name, suffix) = split(field(args, "ref"));
    let flag = match args.get("strict") {
        None => None,
        Some(Value::Bool(v)) => Some(*v),
        _ => return halt("Invalid strict flag"),
    };
    let mode = match args.get("mode") {
        None => {
            if flag == Some(true) {
                "strict"
            } else {
                "cooperative"
            }
        }
        Some(m) => m.text().unwrap_or(""),
    };
    if mode != "strict" && mode != "cooperative" {
        return halt("Invalid mode");
    }
    let strict = mode == "strict";
    if flag.is_some() && flag != Some(strict) {
        return halt("Conflicting modes");
    }
    if field(args, "ref").contains('#') && suffix.is_empty() {
        return halt("Empty digest");
    }
    let candidate = match args.get("your_hash") {
        None => suffix.clone(),
        Some(Value::Str(h)) => normalize(h),
        _ => return halt("Invalid hash type"),
    };
    if !suffix.is_empty() && !candidate.starts_with(&suffix) && !suffix.starts_with(&candidate) {
        return halt("Conflicting reference and digest");
    }
    let supplied = !candidate.is_empty();
    if !supplied && (field(args, "ref").contains('#') || args.get("your_hash").is_some()) {
        return halt("Empty digest");
    }
    let version_ok = match args.get("your_canonicalization") {
        None => !supplied,
        Some(Value::Num(n)) => n == "3",
        _ => false,
    };
    if strict && !version_ok {
        return halt("Canonicalization mismatch or missing version");
    }
    let full;
    let stub;
    let variant;
    let scheme;
    if name == "vocab" || name == "catalog" {
        let roots = roots(rows)?;
        full = if name == "vocab" { roots.0 } else { roots.1 };
        scheme = if name == "vocab" {
            "sema-semantic-set-v1"
        } else {
            "sema-catalog-v1"
        };
        if supplied && field(args, "your_scheme") != scheme {
            return halt("Root scheme required or mismatched");
        }
        stub = full[..16].to_string();
        variant = if rows.len() == crate::rules::COUNT {
            edition.to_string()
        } else {
            String::new()
        };
    } else {
        let Some(i) = find(name, rows) else {
            return halt("Unknown pattern");
        };
        let row = &rows[i];
        full = hexref(boot(row)).to_string();
        stub = field(boot(row), "sema_stub").to_string();
        scheme = "mh:SHA-256";
        if args.get("your_scheme").is_some() && field(args, "your_scheme") != scheme {
            return halt("Unexpected identity scheme");
        }
        variant = field(row, "variant_sha256").to_string();
    }
    if !suffix.is_empty() && suffix != stub && suffix != full {
        return halt("Invalid reference digest");
    }
    let exact = full == candidate;
    let prefix = stub == candidate;
    let same_rule = if let Some(remote) = args.get("your_variant") {
        if variant.is_empty() {
            return halt("No complete compiled variant");
        }
        if remote.text().unwrap_or("").is_empty() {
            return halt("Expected a variant digest");
        }
        if !version_ok {
            return halt("Variant requires canonicalization 3");
        }
        Some(remote.text() == Some(variant.as_str()))
    } else {
        None
    };
    // A variant request always requires the complete definition, even when
    // cooperative mode would otherwise accept a prefix for drift detection.
    let verdict = match (supplied, exact, prefix) {
        (false, _, _) => "PROVIDE_HASH",
        (_, true, _) if same_rule == Some(false) => "CONTRACT_MISMATCH",
        (_, true, _) => "PROCEED",
        (_, _, true) if strict || same_rule.is_some() => "REQUIRE_FULL_HASH",
        (_, _, true) => "PROCEED",
        _ => "HALT",
    };
    let variant_checked = verdict == "PROCEED" && same_rule == Some(true);
    let reference = format!("sema:{}#mh:SHA-256:{}", name, full);
    let aggregate = name == "vocab" || name == "catalog";
    let canonical = if aggregate {
        reference.clone()
    } else {
        format!("{}#{}", name, stub)
    };
    let mut response = json!({
        "verdict":verdict, "full_sema_id":reference, "canonical_stub":stub,
        "root_scheme":scheme, "canonicalization":3, "version_warning":!version_ok,
        "variant_sha256":(!variant.is_empty()).then_some(variant),
        "variant_checked":variant_checked, "mode":mode, "canonical_ref":canonical
    });
    response[if aggregate { "scope" } else { "handle" }] = json!(name);
    if verdict == "PROCEED" {
        response["verified_ref"] = json!(canonical);
        response["assurance"] = json!(if exact { "full_hash" } else { "prefix" });
    }
    Ok(response.to_string())
}
