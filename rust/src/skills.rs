// The read-only Agent Skills edition. The cards are embedded at build time and
// every load re-verifies them against the pins below: the file digest, the
// card count and both roots of the agent-skills 0.2.0 manifest (library.json).
use crate::json::{parse, Value};
use crate::{field, identity};

const CARDS: &str = include_str!("../../libraries/agent-skills/cards.jsonl");
const DIGEST: &str = "aaede38e209dbf5688b790862f6dc6c92aa285a0c1448775de5153bc2ed12274";
const COUNT: usize = 184;
const SEMANTIC: &str = "0cba0b4b5b43dd987eff7fc6c8e5664b16a06762c86b868f28a4cc76d7a2fb2e";
const CATALOG: &str = "725a63774106169a64522dceb2e4e526712d9ec698e90570435eae40672be8f3";

// Rows keep file order. Each is {"handle": name, "bootstrap": export object}.
// References inside dependencies are not resolved here.
pub(crate) fn load() -> Result<Vec<Value>, String> {
    let digest = identity::sha256(CARDS.as_bytes());
    if digest != DIGEST {
        return Err(format!(
            "agent-skills cards.jsonl has SHA-256 {digest}, expected {DIGEST}"
        ));
    }
    let mut rows = Vec::new();
    let mut bindings: Vec<(String, String)> = Vec::new();
    for (at, line) in (1..).zip(CARDS.lines()) {
        let Some(card @ Value::Obj(_)) = parse(line) else {
            return Err(format!("agent-skills line {at} is not a JSON object"));
        };
        // Strictly ascending byte order also rules out empty and repeated handles.
        let handle = field(&card, "handle").to_string();
        let previous = bindings.last().map_or("", |pair| pair.0.as_str());
        if handle.as_str() <= previous {
            return Err(format!(
                "agent-skills line {at}: handle {handle:?} must sort strictly after {previous:?}"
            ));
        }
        let Some(hash) = identity::card_hash(&card) else {
            return Err(format!(
                "agent-skills line {at}: {handle} has no v3 identity"
            ));
        };
        let stub = &hash[..4];
        let expected = [
            ("sema_id", format!("sema:{handle}#mh:SHA-256:{hash}")),
            ("sema_stub", stub.to_string()),
            ("sema_ref", format!("{handle}#{stub}")),
        ];
        for (key, want) in expected {
            let got = field(&card, key);
            if got != want {
                return Err(format!(
                    "agent-skills line {at}: {key} is {got:?}, expected {want:?}"
                ));
            }
        }
        bindings.push((handle.clone(), hash));
        rows.push(Value::Obj(vec![
            ("handle".to_string(), Value::Str(handle)),
            ("bootstrap".to_string(), card),
        ]));
    }
    if rows.len() != COUNT {
        return Err(format!(
            "agent-skills has {} cards, expected {COUNT}",
            rows.len()
        ));
    }
    // An invalid handle makes identity::roots return empty strings, which fail here.
    let (semantic, catalog) = identity::roots(&bindings);
    if semantic != SEMANTIC {
        return Err(format!(
            "agent-skills semantic root is {semantic:?}, expected {SEMANTIC}"
        ));
    }
    if catalog != CATALOG {
        return Err(format!(
            "agent-skills catalog root is {catalog:?}, expected {CATALOG}"
        ));
    }
    Ok(rows)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn loads_every_verified_card_in_file_order() {
        let rows = load().expect("the embedded edition verifies");
        assert_eq!(rows.len(), COUNT);
        let mut previous = "";
        for row in &rows {
            let Value::Obj(fields) = row else {
                panic!("row is not an object")
            };
            assert_eq!(fields.len(), 2);
            assert_eq!(fields[0].0, "handle");
            assert_eq!(fields[1].0, "bootstrap");
            let handle = field(row, "handle");
            assert!(handle > previous);
            assert_eq!(field(&fields[1].1, "handle"), handle);
            previous = handle;
        }
        let example = rows
            .iter()
            .find(|row| field(row, "handle") == "BehaviorTestSlices")
            .expect("the example card is present");
        let card = example
            .get("bootstrap")
            .expect("the row carries its export object");
        assert_eq!(field(card, "sema_ref"), "BehaviorTestSlices#2255");
    }
}
