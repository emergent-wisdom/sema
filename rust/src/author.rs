// Checks a single candidate against an already loaded catalog. No writes or
// updates to dependents. A caller accepts or rejects the returned candidate.
use crate::canonical;
use crate::identity::card_hash;
use crate::json::{quote, Value};

fn field<'a>(obj: &'a Value, key: &str) -> Option<&'a str> {
    obj.get(key).and_then(|v| v.text())
}

fn text<'a>(obj: &'a Value, key: &str) -> Result<&'a str, String> {
    match field(obj, key) {
        Some(s) if !crate::identity::normalized(s).is_empty() => Ok(s),
        _ => Err(format!("Expected nonempty text in {}", key)),
    }
}

fn list<'a>(value: &'a Value, key: &str) -> Result<&'a [Value], String> {
    match value {
        Value::List(items) if !items.is_empty() => Ok(items.as_slice()),
        _ => Err(format!("Expected a nonempty list in {}", key)),
    }
}

fn supplied(card: &Value, key: &str, expected: &str) -> Result<(), String> {
    if card.get(key).is_some() && field(card, key) != Some(expected) {
        return Err(format!("{} disagrees with the computed value", key));
    }
    Ok(())
}

pub fn handle_ok(handle: &str) -> bool {
    if handle.len() < 2 || handle.len() > 50 || !handle.as_bytes()[0].is_ascii_uppercase() {
        return false;
    }
    for ch in handle.as_bytes() {
        if !ch.is_ascii_alphanumeric() {
            return false;
        }
    }
    true
}

fn alias_ok(name: &str) -> bool {
    if name.is_empty() || !name.as_bytes()[0].is_ascii_lowercase() {
        return false;
    }
    let mut separator = false;
    for &ch in name.as_bytes() {
        if ch == b'_' && !separator {
            separator = true;
        } else if ch.is_ascii_lowercase() || ch.is_ascii_digit() {
            separator = false;
        } else {
            return false;
        }
    }
    !separator
}

fn level(layer: &str) -> u8 {
    match layer {
        "Infrastructure" => 0,
        "Physics" => 1,
        "Mind" => 2,
        "Society" => 3,
        _ => 4,
    }
}

fn taxonomy(meta: &Value) -> Result<(&str, &str), String> {
    let path = match meta.get("path") {
        Some(Value::List(path)) if path.len() == 2 => path,
        _ => return Err("Expected _meta.path with a layer and category".to_string()),
    };
    let layer = path[0].text().unwrap_or("");
    let category = path[1].text().unwrap_or("");
    let known = match layer {
        "Infrastructure" => matches!(
            category,
            "Data Structures" | "Dynamics" | "Primitives" | "Safety" | "Verification"
        ),
        "Physics" => matches!(category, "Dynamics" | "Primitives" | "Time"),
        "Mind" => matches!(
            category,
            "Dynamics" | "Inference" | "Memory" | "Reasoning" | "Strategy"
        ),
        "Society" => matches!(
            category,
            "Coordination" | "Dynamics" | "Economics" | "Governance" | "Protocols" | "Roles"
        ),
        _ => false,
    };
    if !known {
        return Err("Unknown _meta.path".to_string());
    }
    for key in ["ring", "tier"] {
        let Some(Value::Num(n)) = meta.get(key) else {
            return Err(format!("Expected numeric _meta.{}", key));
        };
        if !matches!(n.as_str(), "0" | "1" | "2") && !(key == "tier" && n == "3") {
            return Err(format!("Invalid _meta.{}", key));
        }
    }
    for key in ["related", "supersedes"] {
        if let Some(value) = meta.get(key) {
            let Value::List(items) = value else {
                return Err(format!("Expected _meta.{} list", key));
            };
            for item in items {
                if item.text().is_none() {
                    return Err(format!("Expected text in _meta.{}", key));
                }
            }
        }
    }
    Ok((layer, category))
}

fn string_list(value: &Value) -> bool {
    let Value::List(items) = value else {
        return false;
    };
    items.iter().all(|v| v.text().is_some()) && crate::schema::unique(items)
}

fn subschema(value: &Value) -> bool {
    matches!(value, Value::Bool(_)) || schema_fields(value)
}

// Schema literals and property names are compared exactly at execution.
// Require them to survive Sema text normalization unchanged. A title or a
// description never decides a payload, so ordinary prose rules apply there.
fn stable_schema_text(value: &Value) -> bool {
    match value {
        Value::Str(s) => crate::identity::normalized(s) == *s,
        Value::List(items) => items.iter().all(stable_schema_text),
        Value::Obj(fields) => fields
            .iter()
            .all(|(k, v)| crate::identity::normalized(k) == *k && stable_schema_text(v)),
        _ => true,
    }
}

// Conservative subset of Draft 7 keywords used in Bootstrap. Reject
// unsupported schema features instead of claiming full schema validation.
pub fn schema_ok(schema: &Value) -> bool {
    crate::schema::supported(schema) && schema_fields(schema)
}

fn schema_fields(schema: &Value) -> bool {
    let Value::Obj(fields) = schema else {
        return false;
    };
    for (name, value) in fields {
        match name.as_str() {
            "type" => match value.text().unwrap_or("") {
                "object" | "array" | "string" | "integer" | "number" | "boolean" | "null" => {}
                _ => return false,
            },
            "description" | "title" => {
                if value.text().is_none() {
                    return false;
                }
            }
            "format" => {
                if value.text().is_none() || !stable_schema_text(value) {
                    return false;
                }
            }
            "properties" => {
                let Value::Obj(props) = value else {
                    return false;
                };
                for (key, child) in props {
                    if crate::identity::normalized(key) != *key || !subschema(child) {
                        return false;
                    }
                }
            }
            "additionalProperties" | "items" | "propertyNames" | "not" => {
                if !subschema(value) {
                    return false;
                }
            }
            "anyOf" | "oneOf" => {
                let Value::List(branches) = value else {
                    return false;
                };
                if branches.is_empty() || !branches.iter().all(subschema) {
                    return false;
                }
            }
            "dependencies" => {
                let Value::Obj(deps) = value else {
                    return false;
                };
                if !stable_schema_text(value) || !deps.iter().all(|(_, names)| string_list(names)) {
                    return false;
                }
            }
            "minimum" | "maximum" | "exclusiveMinimum" | "exclusiveMaximum" => {
                if !matches!(value, Value::Num(_)) {
                    return false;
                }
            }
            "minItems" | "maxItems" | "minLength" | "maxLength" | "minProperties"
            | "maxProperties" => {
                let Value::Num(n) = value else { return false };
                if n.starts_with('-') || n.contains('.') || n.contains('e') || n.contains('E') {
                    return false;
                }
            }
            "enum" => {
                let Value::List(items) = value else {
                    return false;
                };
                if items.is_empty() || !stable_schema_text(value) || !crate::schema::unique(items) {
                    return false;
                }
            }
            "required" => {
                if !string_list(value) || !stable_schema_text(value) {
                    return false;
                }
            }
            "uniqueItems" if matches!(value, Value::Bool(_)) => {}
            // The one regex used by Bootstrap. Reject other patterns at mint.
            "pattern" if value.text() == Some(r"\S") => {}
            "default" | "const" => {
                if !stable_schema_text(value) {
                    return false;
                }
            }
            _ => return false,
        }
    }
    true
}

fn target(reference: &str) -> Option<&str> {
    Some(
        reference
            .strip_prefix("sema:")?
            .split_once("#mh:SHA-256:")?
            .0,
    )
}

fn entry<'a>(handle: &str, catalog: &'a [Value]) -> Option<&'a Value> {
    let index = crate::find(handle, catalog)?;
    Some(crate::boot(&catalog[index]))
}

fn link<'a>(value: &'a Value, owner: &str, catalog: &[Value]) -> Result<&'a str, String> {
    let s = value.text().unwrap_or("");
    let name = target(s).unwrap_or("");
    if !handle_ok(name) || canonical(name, catalog).as_deref() != Some(s) {
        let (_, hash) = crate::protocol::split(s);
        let otherwise = format!("Expected an active full Sema ID, received {}", s);
        return Err(crate::protocol::refusal(name, &hash, &otherwise, catalog));
    }
    if name == owner {
        return Err("A card cannot depend on or extend itself".to_string());
    }
    Ok(name)
}

// Check for a path back to a replaced handle through ordinary or extends
// edges. No traversal is needed for a fresh handle in a closed catalog.
fn cycle(owner: &str, mut pending: Vec<String>, catalog: &[Value]) -> bool {
    let mut visited = Vec::new();
    while let Some(handle) = pending.pop() {
        if handle == owner {
            return true;
        }
        if visited.contains(&handle) {
            continue;
        }
        if let Some(card) = entry(handle.as_str(), catalog) {
            if let Some(parent) = field(card, "extends").and_then(target) {
                pending.push(parent.to_string());
            }
            if let Some(Value::Obj(groups)) = card.get("dependencies") {
                for (_, group) in groups {
                    if let Value::Obj(pairs) = group {
                        for (_, value) in pairs {
                            if let Some(name) = value.text().and_then(target) {
                                pending.push(name.to_string());
                            }
                        }
                    }
                }
            }
        }
        visited.push(handle);
    }
    false
}

fn bindings(
    card: &Value,
    owner: &str,
    meta: &Value,
    layer: &str,
    catalog: &[Value],
) -> Result<Vec<String>, String> {
    let mut names = Vec::new();
    let mut edges = Vec::new();
    if let Some(parent) = card.get("extends") {
        if card.get("derived_from").is_some() {
            return Err("Cannot combine extends and derived_from".to_string());
        }
        edges.push(link(parent, owner, catalog)?.to_string());
    }
    if let Some(deps) = card.get("dependencies") {
        let Value::Obj(groups) = deps else {
            return Err("Expected a dependency object".to_string());
        };
        for (role, group) in groups {
            if !matches!(
                role.as_str(),
                "accepts" | "yields" | "references" | "composes_with"
            ) {
                return Err(format!("Unknown dependency category {}", role));
            }
            let Value::Obj(pairs) = group else {
                return Err(format!("Expected object in {}", role));
            };
            if pairs.is_empty() {
                return Err(format!("Empty dependency category {}", role));
            }
            for (name, value) in pairs {
                if !alias_ok(name.as_str()) || names.contains(name) {
                    return Err(format!("Invalid or repeated dependency alias {}", name));
                }
                let dep = link(value, owner, catalog)?;
                if role == "accepts" || role == "composes_with" {
                    let source = entry(dep, catalog).ok_or("Missing dependency card")?;
                    let (dep_layer, _) =
                        taxonomy(source.get("_meta").ok_or("Missing dependency metadata")?)?;
                    if level(dep_layer) > level(layer) {
                        return Err(format!(
                            "Structural dependency {} is in a higher layer",
                            dep
                        ));
                    }
                }
                // Compare handles even when the soft link uses a stub or a full ID.
                if let Some(Value::List(related)) = meta.get("related") {
                    for item in related {
                        if item
                            .text()
                            .is_some_and(|s| crate::protocol::split(s).0.trim() == dep)
                        {
                            return Err(format!("{} is both related and a dependency", dep));
                        }
                    }
                }
                names.push(name.clone());
                edges.push(dep.to_string());
            }
        }
    }
    if canonical(owner, catalog).is_some() && cycle(owner, edges, catalog) {
        return Err(format!("Dependency cycle through {}", owner));
    }
    Ok(names)
}

// Only a plain name between two pairs of braces is a placeholder. Other braces
// are ordinary text. Nested JSON ends in two of them.
fn placeholders(mut s: &str, unused: &mut Vec<String>, names: &[String]) -> Result<(), String> {
    while let Some((before, rest)) = s.split_once("}}") {
        s = rest;
        let mut raw = before;
        while let Some((_, inner)) = raw.split_once("{{") {
            raw = inner;
        }
        let key = raw.trim_start_matches('{').trim().to_string();
        if raw.len() == before.len()
            || key.is_empty()
            || !key.chars().all(|c| c.is_ascii_alphanumeric() || c == '_')
        {
            continue;
        }
        if !names.contains(&key) {
            return Err(format!("Undeclared placeholder {}", raw));
        }
        unused.retain(|name| name != &key);
    }
    Ok(())
}

fn wired(name: &str, names: &[String]) -> bool {
    let mut key = String::new();
    for c in name.chars() {
        if c.is_ascii_uppercase() && !key.is_empty() {
            key.push('_');
        }
        key.push(c.to_ascii_lowercase());
    }
    names.contains(&key)
}

fn signature_ok(sig: &str, names: &[String]) -> bool {
    let Some((verb, args)) = sig.split_once('(') else {
        return false;
    };
    let Some(body) = args.strip_suffix(')') else {
        return false;
    };
    if verb.is_empty() || !verb.as_bytes()[0].is_ascii_uppercase() || !wired(verb, names) {
        return false;
    }
    for c in verb.as_bytes() {
        if !c.is_ascii_alphabetic() {
            return false;
        }
    }
    for part in body.split(',') {
        let noun = part.split_once('=').map(|p| p.0).unwrap_or(part);
        if !wired(noun.trim(), names) {
            return false;
        }
    }
    true
}

pub fn author(card: &Value, mint: bool, catalog: &[Value]) -> Result<String, String> {
    let Value::Obj(fields) = card else {
        return Err("Expected a card object".to_string());
    };
    let handle = text(card, "handle")?;
    if !handle_ok(handle) {
        return Err("Expected a 2-50 character uppercase-led alphanumeric handle".to_string());
    }
    text(card, "mechanism")?;
    let meta = card.get("_meta").ok_or("Missing _meta")?;
    let (layer, category) = taxonomy(meta)?;
    if category == "Data Structures" && card.get("data_schema").is_none() {
        return Err("Data Structures require data_schema".to_string());
    }
    let names = bindings(card, handle, meta, layer, catalog)?;
    let mut unused = names.clone();
    for (name, value) in fields {
        match name.as_str() {
            "handle" | "_meta" | "extends" | "dependencies" | "sema_stub" | "sema_id"
            | "sema_ref" | "sema_layer" | "sema_category" => {}
            "mechanism" | "gloss" => placeholders(text(card, name)?, &mut unused, &names)?,
            "derived_from" => {
                if mint {
                    return Err("Use extends for new cards. derived_from is for historical verification only.".into());
                }
                text(card, name)?;
            }
            "data_schema" => {
                if !schema_ok(value) {
                    return Err("This data_schema is malformed or uses JSON Schema that this agent does not support. rust/README.md lists the supported keywords. Property names and literal values must already use NFC and Sema whitespace.".to_string());
                }
            }
            "parameters" => {
                for item in list(value, name)? {
                    for key in ["name", "type", "range", "description"] {
                        if item.get(key).is_none() {
                            return Err(format!("Parameter missing {}", key));
                        }
                    }
                }
            }
            "signature" => {
                for item in list(value, name)? {
                    if !signature_ok(item.text().unwrap_or(""), &names) {
                        return Err("Invalid signature or undeclared signature type".to_string());
                    }
                }
            }
            "preconditions" | "postconditions" | "invariants" | "failure_modes" => {
                for item in list(value, name)? {
                    let s = item.text().ok_or("Expected a text list")?;
                    if crate::identity::normalized(s).is_empty() {
                        return Err(format!("Empty text in {}", name));
                    }
                    placeholders(s, &mut unused, &names)?;
                }
            }
            _ => return Err(format!("Unknown card field {}", name)),
        }
    }
    if !unused.is_empty() {
        return Err(format!("Unused dependency {}", unused[0]));
    }
    let hash = card_hash(card).ok_or("Unsupported canonical hash input")?;
    let id = format!("sema:{}#mh:SHA-256:{}", handle, hash);
    let stub = &hash[..4];
    let reference = format!("{}#{}", handle, stub);
    let mut output = fields.clone();
    for (name, expected) in [
        ("sema_id", id.as_str()),
        ("sema_ref", reference.as_str()),
        ("sema_stub", stub),
        ("sema_layer", layer),
        ("sema_category", category),
    ] {
        if mint {
            output.retain(|pair| pair.0.as_str() != name);
            output.push((name.to_string(), Value::Str(expected.to_string())));
        } else {
            supplied(card, name, expected)?;
        }
    }
    if mint {
        Ok(format!(
            "{{\"valid\":true,\"sema_id\":{},\"card\":{}}}",
            quote(&id),
            Value::Obj(output).encode()
        ))
    } else {
        Ok(format!("{{\"valid\":true,\"sema_id\":{}}}", quote(&id)))
    }
}
