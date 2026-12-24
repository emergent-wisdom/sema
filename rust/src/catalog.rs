// Each edition binds one ordered export to its own generated function indices.
use crate::json::{parse, Value};
use crate::{field, identity, rules};

// Agent Skills 0.2.0 manifest roots. Adding rules must preserve these identities.
const SEMANTIC: &str = "0cba0b4b5b43dd987eff7fc6c8e5664b16a06762c86b868f28a4cc76d7a2fb2e";
const CATALOG: &str = "725a63774106169a64522dceb2e4e526712d9ec698e90570435eae40672be8f3";

/// A built-in vocabulary with a dedicated set of compiled checks.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Library {
    Bootstrap,
    AgentSkills,
}

impl Library {
    pub fn name(self) -> &'static str {
        match self {
            Self::Bootstrap => "Bootstrap",
            Self::AgentSkills => "agent-skills",
        }
    }

    pub const fn count(self) -> usize {
        match self {
            Self::Bootstrap => rules::bootstrap::COUNT,
            Self::AgentSkills => rules::agent_skills::COUNT,
        }
    }

    pub(crate) fn digest(self) -> &'static str {
        match self {
            Self::Bootstrap => rules::bootstrap::DIGEST,
            Self::AgentSkills => rules::agent_skills::DIGEST,
        }
    }

    pub(crate) fn run(self, id: usize, args: &[u32]) -> bool {
        match self {
            Self::Bootstrap => rules::bootstrap::run(id, args),
            Self::AgentSkills => rules::agent_skills::run(id, args),
        }
    }

    pub(crate) fn load(self) -> Result<Vec<Value>, String> {
        let data = match self {
            Self::Bootstrap => include_str!(concat!(env!("OUT_DIR"), "/bootstrap.jsonl")),
            Self::AgentSkills => include_str!(concat!(env!("OUT_DIR"), "/agent_skills.jsonl")),
        };
        let name = self.name();
        if identity::sha256(data.as_bytes()) != self.digest() {
            return Err(format!("{name} catalog digest mismatch"));
        }
        let mut rows = Vec::with_capacity(self.count());
        let mut bindings: Vec<(String, String)> = Vec::with_capacity(self.count());
        for line in data.lines() {
            let row = parse(line).ok_or("Invalid embedded record")?;
            let card = row.get("bootstrap").ok_or("Missing card")?;
            let rule = row.get("variant").ok_or("Missing rule")?;
            let handle = field(&row, "handle");
            let previous = bindings.last().map_or("", |pair| pair.0.as_str());
            let hash = identity::card_hash(card).ok_or("Missing v3 identity")?;
            let stub = &hash[..4];
            let id = format!("sema:{handle}#mh:SHA-256:{hash}");
            if handle <= previous
                || handle != field(card, "handle")
                || field(card, "sema_stub") != stub
                || field(card, "sema_ref") != format!("{handle}#{stub}")
                || field(card, "sema_id") != id
                || matches!(card.get("data_schema"), Some(s) if !crate::author::schema_ok(s))
                || field(rule, "ref") != id
                || !matches!(rule.get("inputs"),Some(Value::Obj(inputs)) if !inputs.is_empty())
                || identity::sha256(rule.encode().as_bytes()) != field(&row, "variant_sha256")
            {
                return Err(format!("Invalid {name} card or rule binding for {handle}"));
            }
            bindings.push((handle.to_owned(), hash));
            rows.push(row);
        }
        if rows.len() != self.count() {
            return Err(format!("{name} catalog count mismatch"));
        }
        if self == Self::AgentSkills {
            let (semantic, catalog) = identity::roots(&bindings);
            if semantic != SEMANTIC || catalog != CATALOG {
                return Err(format!("Unexpected {name} manifest roots"));
            }
        }
        Ok(rows)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{boot, find};

    #[test]
    fn both_catalogs_are_indexed_in_handle_order() {
        for library in [Library::Bootstrap, Library::AgentSkills] {
            let rows = library.load().unwrap();
            assert_eq!(rows.len(), library.count());
            for (i, row) in rows.iter().enumerate() {
                let handle = field(row, "handle");
                assert_eq!(find(handle, &rows), Some(i));
                assert_eq!(field(boot(row), "handle"), handle);
                if i > 0 {
                    assert!(field(&rows[i - 1], "handle") < handle);
                }
            }
        }
    }
}
