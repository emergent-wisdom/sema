// Reviewed annotations are indexed separately from the definitions and rules.
// They never enter a workspace record, a card hash or a peer's proposal.
use crate::json::{parse, quote, Value};
use crate::session::Session;
use crate::{boot, field, identity, protocol, Answer, Library};
use serde_json::{json, Value as Json};
use std::collections::{BTreeSet, VecDeque};

const SOURCE: &str = include_str!("../../verification/rattle/coverage.jsonl");
const SKILLS: &str = include_str!("../../verification/rattle/skills/coverage.jsonl");

pub struct Review {
    raw: &'static str,
    pub summary: Json,
}

// Keep the relation and alias of every edge, even when two lead to one card.
pub fn links(card: &Value) -> Vec<(&str, Option<&str>, &str)> {
    let mut edges = Vec::new();
    if let Some(Value::Obj(groups)) = card.get("dependencies") {
        for (relation, group) in groups {
            if let Value::Obj(refs) = group {
                for (alias, target) in refs {
                    edges.push((
                        relation.as_str(),
                        Some(alias.as_str()),
                        target.text().unwrap_or(""),
                    ));
                }
            }
        }
    }
    if let Some(parent) = card.get("extends") {
        edges.push(("extends", None, parent.text().unwrap_or("")));
    }
    edges
}

fn validate(raw: &str, row: &Value, rows: &[Value]) -> Result<Json, String> {
    let handle = field(row, "handle");
    let review = parse(raw).ok_or("Malformed clause review")?;
    let rule = row.get("variant").ok_or("Missing variant")?;
    if field(&review, "schema") != "sema-coverage-v2"
        || field(&review, "definition_verification") != "incomplete"
        || field(&review, "handle") != handle
        || field(&review, "ref") != field(boot(row), "sema_id")
        || field(&review, "variant_sha256") != field(row, "variant_sha256")
        || ["kind", "scope", "predicate"]
            .iter()
            .any(|key| field(&review, key) != field(rule, key))
    {
        return Err(format!("Stale clause review for {handle}"));
    }
    let Some(Value::List(deps)) = review.get("dependencies") else {
        return Err(format!("Missing dependency review for {handle}"));
    };
    let mut expected = links(boot(row)).into_iter().collect::<BTreeSet<_>>();
    for edge in deps {
        let reference = field(edge, "ref");
        let target = &rows[protocol::resolve(reference, rows)?];
        let alias = match edge.get("alias") {
            Some(Value::Null) => None,
            Some(Value::Str(s)) => Some(s.as_str()),
            _ => return Err(format!("Invalid dependency alias for {handle}")),
        };
        if !expected.remove(&(field(edge, "relation"), alias, reference))
            || field(edge, "status") != "separate"
            || field(edge, "handle") != field(target, "handle")
            || reference != field(boot(target), "sema_id")
            || field(edge, "variant_sha256") != field(target, "variant_sha256")
            || field(edge, "kind")
                != field(target.get("variant").ok_or("Missing target rule")?, "kind")
        {
            return Err(format!("Invalid dependency review for {handle}"));
        }
    }
    if !expected.is_empty() {
        return Err(format!("Incomplete dependency review for {handle}"));
    }
    let Some(Value::List(clauses)) = review.get("clauses") else {
        return Err(format!("Missing clauses for {handle}"));
    };
    let (mut checked, mut partial, mut unchecked) = (0, 0, 0);
    let mut open = Vec::new();
    for clause in clauses {
        if field(clause, "status") != "checked" {
            open.push(field(clause, "path"));
        }
        match field(clause, "status") {
            "checked" => checked += 1,
            "partial" => partial += 1,
            "unchecked" => unchecked += 1,
            _ => return Err(format!("Invalid clause status for {handle}")),
        }
    }
    Ok(json!({
        "tool":"sema_coverage", "definition_verification":field(&review, "definition_verification"),
        "checked":checked, "partial":partial, "unchecked":unchecked, "open_on_pass":open
    }))
}

pub fn load(library: Library, rows: &[Value]) -> Result<Vec<Review>, String> {
    let (source, pin) = match library {
        Library::Bootstrap => (SOURCE, env!("SEMA_COVERAGE_SHA256")),
        Library::AgentSkills => (SKILLS, env!("SEMA_SKILL_COVERAGE_SHA256")),
    };
    if identity::sha256(source.as_bytes()) != pin || source.lines().count() != rows.len() {
        return Err(format!(
            "{} clause review digest or size mismatch",
            library.name()
        ));
    }
    source
        .lines()
        .zip(rows)
        .map(|(raw, row)| {
            Ok(Review {
                raw,
                summary: validate(raw, row, rows)?,
            })
        })
        .collect()
}

pub fn resolve(id: usize, state: &Session) -> Answer {
    let Value::Obj(mut fields) = state.rows[id].clone() else {
        return Err("Invalid catalog row".into());
    };
    let review = match state.reviews.get(id) {
        Some(review) => parse(review.raw).ok_or("Invalid clause review")?,
        None => Value::Null,
    };
    fields.push(("coverage".into(), review));
    Ok(Value::Obj(fields).encode())
}

pub fn report(start: usize, args: &Value, state: &Session) -> Answer {
    let depth = match args.get("depth") {
        None => 0,
        Some(Value::Num(n)) => n
            .parse::<u64>()
            .map_err(|_| "Expected nonnegative integer depth")?,
        _ => return Err("Expected nonnegative integer depth".into()),
    };
    let mut queue = VecDeque::from([(start, 0u64)]);
    let mut seen = vec![false; state.rows.len()];
    seen[start] = true;
    let mut records = Vec::new();
    while let Some((id, distance)) = queue.pop_front() {
        let row = &state.rows[id];
        let handle = field(row, "handle");
        let review = state
            .reviews
            .get(id)
            .ok_or_else(|| format!("No clause review for {handle}"))?;
        records.push(format!("{}:{}", quote(handle), review.raw));
        if distance < depth {
            // Match the relation and alias order in the review and Python resolver.
            let mut edges = links(boot(row));
            edges.sort_unstable();
            for (_, _, target) in edges {
                let next = protocol::resolve(target, &state.rows)?;
                if !seen[next] {
                    seen[next] = true;
                    queue.push_back((next, distance + 1));
                }
            }
        }
    }
    Ok(format!(
        "{{\"root\":{},\"depth\":{},\"count\":{},\"records\":{{{}}}}}",
        quote(field(&state.rows[start], "handle")),
        depth,
        records.len(),
        records.join(",")
    ))
}

// Presence in the same batch means only that a separate predicate ran.
pub fn direct(id: usize, batch: &[usize], rows: &[Value]) -> Result<Json, String> {
    let mut included = BTreeSet::new();
    let mut separate = BTreeSet::new();
    for (_, _, target) in links(boot(&rows[id])) {
        let next = protocol::resolve(target, rows)?;
        let name = field(&rows[next], "handle");
        if batch.contains(&next) {
            included.insert(name);
        } else {
            separate.insert(name);
        }
    }
    Ok(json!({"included":included,"separate":separate}))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn stale_identity_or_claimed_dependency_execution_invalidates_the_review() {
        let rows = crate::Library::Bootstrap.load().unwrap();
        let id = crate::find("Vote", &rows).unwrap();
        let original: Json = serde_json::from_str(SOURCE.lines().nth(id).unwrap()).unwrap();
        for path in [
            "/ref",
            "/variant_sha256",
            "/definition_verification",
            "/dependencies/0/variant_sha256",
            "/dependencies/0/alias",
            "/dependencies/0/status",
        ] {
            let mut altered = original.clone();
            *altered.pointer_mut(path).unwrap() = json!("checked");
            assert!(
                validate(&altered.to_string(), &rows[id], &rows).is_err(),
                "{path}"
            );
        }
    }
}
