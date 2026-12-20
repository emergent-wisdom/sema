// Identity over Sema v3 export data. Hashes of JSON children are lowercase
// hex inside cards. Vocabulary roots use raw digest bytes instead.
use crate::json::Value;

use sha2::{Digest, Sha256};
use unicode_normalization::UnicodeNormalization;

fn digest(bytes: &[u8]) -> [u8; 32] {
    Sha256::digest(bytes).into()
}
pub(crate) fn hex(bytes: &[u8]) -> String {
    let digits = b"0123456789abcdef";
    let mut out = String::new();
    for &byte in bytes {
        out.push(digits[(byte >> 4) as usize] as char);
        out.push(digits[(byte & 15) as usize] as char);
    }
    out
}

pub fn sha256(bytes: &[u8]) -> String {
    hex(&digest(bytes))
}

pub(crate) fn normalized(text: &str) -> String {
    // Python collapses the four information separators as well as Unicode whitespace.
    let mut out = String::new();
    let mut space = false;
    for ch in text.nfc() {
        if ch.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&ch) {
            space = !out.is_empty();
            continue;
        }
        if space {
            out.push(' ');
            space = false;
        }
        out.push(ch);
    }
    out
}

// The parser supplies strict JSON tokens. Integers keep their full precision,
// while real tokens are finite binary64 values, including signed zero.
fn number(text: &str) -> Option<String> {
    if text == "-0" {
        return Some("0".to_string());
    }
    if !text.contains('.') && !text.contains('e') && !text.contains('E') {
        return Some(text.to_string());
    }
    let value = text.parse::<f64>().ok()?;
    if !value.is_finite() {
        return None;
    }

    // Rust Debug supplies the shortest digit count and Python's fixed
    // notation window [-4, 15]. At halfway cases its last digit can differ
    // from Python's ties-to-even result. Round at that exact precision and
    // keep the original spelling if the nearest decimal fails to round-trip.
    let shortest = format!("{:?}", value);
    let (mantissa, scientific) = match shortest.as_str().split_once('e') {
        Some((m, _)) => (m, true),
        None => (shortest.as_str(), false),
    };
    let places = mantissa
        .split_once('.')
        .map(|parts| parts.1.len())
        .unwrap_or(0);
    let nearest = if scientific {
        format!("{:.*e}", places, value)
    } else {
        format!("{:.*}", places, value)
    };
    let spelling = if nearest == shortest || nearest.as_str().parse::<f64>().ok()? == value {
        nearest
    } else {
        shortest
    };
    if let Some((significand, exponent)) = spelling.as_str().split_once('e') {
        let mut result = significand.to_string();
        result.push('e');
        let digits = if let Some(rest) = exponent.strip_prefix('-') {
            result.push('-');
            rest
        } else {
            result.push('+');
            exponent.strip_prefix('+').unwrap_or(exponent)
        };
        if digits.len() < 2 {
            result.push('0');
        }
        result.push_str(digits);
        return Some(result);
    }
    Some(spelling)
}

fn tagged(tag: &str, text: &str) -> String {
    let mut data = tag.as_bytes().to_vec();
    data.extend_from_slice(text.as_bytes());
    sha256(&data)
}

fn dict_hash(mut entries: Vec<(String, String)>) -> Option<String> {
    entries.sort_unstable_by(|a, b| a.0.cmp(&b.0));
    let mut buf = b"d:".to_vec();
    for i in 0..entries.len() {
        if i > 0 && entries[i - 1].0 == entries[i].0 {
            return None;
        }
        buf.extend_from_slice(tagged("s:", entries[i].0.as_str()).as_bytes());
        buf.extend_from_slice(entries[i].1.as_bytes());
    }
    Some(sha256(&buf))
}

fn merkle(value: &Value) -> Option<String> {
    match value {
        Value::Null => Some(sha256(b"p:null")),
        Value::Bool(flag) => Some(if *flag {
            sha256(b"p:true")
        } else {
            sha256(b"p:false")
        }),
        Value::Num(num) => Some(tagged("p:", number(num.as_str())?.as_str())),
        Value::Str(s) => Some(tagged("s:", normalized(s).as_str())),
        Value::List(items) => {
            let mut buf = b"l:".to_vec();
            for item in items {
                buf.extend_from_slice(merkle(item)?.as_bytes());
            }
            Some(sha256(&buf))
        }
        Value::Obj(pairs) => {
            let mut entries = Vec::new();
            for (key, child) in pairs {
                entries.push((normalized(key), merkle(child)?));
            }
            dict_hash(entries)
        }
    }
}

fn handle_ok(handle: &str) -> bool {
    let bytes = handle.as_bytes();
    if bytes.is_empty() || !bytes[0].is_ascii_alphabetic() {
        return false;
    }
    for &byte in bytes {
        if !byte.is_ascii_alphanumeric() && byte != b'_' && byte != b'-' {
            return false;
        }
    }
    true
}

fn fold(name: &str) -> String {
    let mut out = String::new();
    for ch in name.chars() {
        if ch != '_' && ch != '-' {
            out.push(ch.to_ascii_lowercase());
        }
    }
    out
}

fn dependencies(value: &Value) -> Option<String> {
    let Value::Obj(categories) = value else {
        return merkle(value);
    };
    // Placeholders have card-wide scope. The same spelling reused in two
    // categories is one name, but two distinct spellings may fold together.
    let mut names = Vec::new();
    for (_, nested) in categories {
        if let Value::Obj(items) = nested {
            for (name, _) in items {
                names.push((fold(name.as_str()), name.as_str()));
            }
        }
    }
    let mut result = Vec::new();
    for (category, nested) in categories {
        let key = normalized(category);
        let Value::Obj(items) = nested else {
            result.push((key, merkle(nested)?));
            continue;
        };
        let mut implied = Vec::new();
        let mut explicit = Vec::new();
        for (alias, target) in items {
            if normalized(alias) != *alias {
                return None;
            }
            let Value::Str(raw) = target else { return None };
            let reference = raw.as_str();
            let clean = reference.strip_prefix("sema:").unwrap_or(reference);
            let handle = clean.split_once('#').map(|pair| pair.0).unwrap_or(clean);
            let folded = fold(alias.as_str());
            let mut unique = true;
            for (other_fold, other_alias) in &names {
                if other_fold == &folded && *other_alias != alias.as_str() {
                    unique = false;
                }
            }
            if unique && handle_ok(handle) && fold(handle) == folded {
                implied.push((handle.to_ascii_lowercase(), merkle(target)?));
            } else {
                explicit.push((alias.clone(), merkle(target)?));
            }
        }
        if !explicit.is_empty() {
            implied.push(("@bindings".to_string(), dict_hash(explicit)?));
        }
        result.push((key, dict_hash(implied)?));
    }
    dict_hash(result)
}

pub fn card_hash(card: &Value) -> Option<String> {
    let Value::Obj(fields) = card else {
        return None;
    };
    let mut entries = Vec::new();
    let mut has_parent = false;
    for (name, value) in fields {
        let hash = match name.as_str() {
            "dependencies" => dependencies(value)?,
            "signature" | "data_schema" | "mechanism" | "gloss" | "invariants"
            | "preconditions" | "postconditions" | "parameters" | "failure_modes" => merkle(value)?,
            "extends" | "derived_from" => {
                if has_parent {
                    return None;
                }
                has_parent = true;
                merkle(value)?
            }
            _ => continue,
        };
        entries.push((name.clone(), hash));
    }
    dict_hash(entries)
}

// RFC 9162, section 2.1.1. The input already consists of framed leaf hashes.
fn tree(leaves: &[[u8; 32]]) -> [u8; 32] {
    if leaves.is_empty() {
        return digest(b"");
    }
    if leaves.len() == 1 {
        return leaves[0];
    }
    let mut split = 1;
    while split * 2 < leaves.len() {
        split *= 2;
    }
    let mut node = vec![1u8];
    node.extend_from_slice(&tree(&leaves[..split]));
    node.extend_from_slice(&tree(&leaves[split..]));
    digest(&node)
}

fn nibble(ch: u8) -> Option<u8> {
    if ch.is_ascii_digit() {
        Some(ch - b'0')
    } else if (b'a'..=b'f').contains(&ch) {
        Some(ch - b'a' + 10)
    } else {
        None
    }
}

fn leaf(domain: &[u8], handle: Option<&str>, hash: &str) -> Option<[u8; 32]> {
    let bytes = hash.as_bytes();
    if bytes.len() != 64 {
        return None;
    }
    let mut data = vec![0u8];
    data.extend_from_slice(domain);
    data.push(0);
    if let Some(name) = handle {
        if !handle_ok(name) || name.len() > u32::MAX as usize {
            return None;
        }
        data.extend_from_slice(&(name.len() as u32).to_be_bytes());
        data.extend_from_slice(name.as_bytes());
    }
    for i in 0..32 {
        data.push((nibble(bytes[2 * i])? << 4) | nibble(bytes[2 * i + 1])?);
    }
    Some(digest(&data))
}

fn checked_roots(bindings: &[(String, String)]) -> Option<(String, String)> {
    let mut by_handle = bindings.to_vec();
    by_handle.sort_unstable_by(|a, b| a.0.cmp(&b.0));
    let mut catalog = Vec::new();
    let mut hashes = Vec::new();
    for i in 0..by_handle.len() {
        let (handle, hash) = &by_handle[i];
        if i > 0 && by_handle[i - 1].0 == *handle {
            return None;
        }
        catalog.push(leaf(
            b"sema-catalog-v1",
            Some(handle.as_str()),
            hash.as_str(),
        )?);
        hashes.push(hash.as_str());
    }

    // Lowercase hex preserves unsigned byte order. Deduplicate identities
    // here only. Distinct handles remain independent catalog entries.
    hashes.sort_unstable();
    let mut semantic = Vec::new();
    for i in 0..hashes.len() {
        if i == 0 || hashes[i - 1] != hashes[i] {
            semantic.push(leaf(b"sema-semantic-set-v1", None, hashes[i])?);
        }
    }
    Some((hex(&tree(&semantic)), hex(&tree(&catalog))))
}

// Invalid input returns two empty strings, never a usable digest.
pub fn roots(bindings: &[(String, String)]) -> (String, String) {
    checked_roots(bindings).unwrap_or_default()
}
