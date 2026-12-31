//! Signed observations for the Boolean effects in one EffectBarrier run.
//! The operator supplies the policy. Neither the claimant nor MCP can change it.
use crate::identity::{hex, sha256};
use crate::json::{parse, Value};
use crate::session::Session;
use crate::{boot, evaluate, field, find, Answer};
use ed25519_dalek::{Signature, Signer, SigningKey, VerifyingKey};
use serde_json::{json, Value as Json};
use std::collections::{BTreeMap, BTreeSet};
use std::time::{SystemTime, UNIX_EPOCH};

// This mapping from observations to six inputs is specific to this revision.
// A new definition or rule needs an explicit review of the mapping.
const REF: &str = "sema:EffectBarrier#mh:SHA-256:5a303e4ed54f87b7e8c4193f8a91624e49969de8a2843b2ba3032bbbf8111db7";
// This policy has no conflict resolution procedure. A signed contradiction
// stays unresolved for this run, even if a later reading agrees.
const RULE: &str = "03315c488ec18a0931e57e860eafd5d508a28af07c903c5cc26e308eac607ba6";
const SCHEMA: &str = "sema-effect-claim-v1";
const MAX_TIME: u64 = (1 << 53) - 1; // Exact integer milliseconds in JSON clients.

struct Requirement {
    source: String,
    key: VerifyingKey,
    expected: String,
}

pub(crate) struct Policy {
    run: String,
    target: String,
    start: u64,
    deadline: u64,
    required: BTreeMap<String, Requirement>,
    digest: String,
}

fn shape(v: &Value, names: &[&str]) -> Result<(), String> {
    if matches!(v, Value::Obj(fields) if fields.len() == names.len())
        && names.iter().all(|k| v.get(k).is_some())
    {
        Ok(())
    } else {
        Err(format!(
            "Expected exactly these fields: {}",
            names.join(", ")
        ))
    }
}

fn label(s: &str) -> Result<&str, String> {
    if (1..=128).contains(&s.len())
        && s.bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"-_.:".contains(&b))
    {
        Ok(s)
    } else {
        Err("Expected a 1–128 byte ASCII label using letters, digits or -_.:".into())
    }
}

fn integer(v: &Value, name: &str) -> Result<u64, String> {
    if let Some(Value::Num(n)) = v.get(name) {
        if let Ok(i @ 0..=MAX_TIME) = n.parse() {
            return Ok(i);
        }
    }
    Err(format!("Invalid unsigned integer for {name}"))
}

fn decode<const N: usize>(s: &str) -> Result<[u8; N], String> {
    if s.len() != 2 * N
        || !s
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
    {
        return Err(format!("Expected {N} bytes in lowercase hex"));
    }
    let mut bytes = [0; N];
    for (i, out) in bytes.iter_mut().enumerate() {
        *out = u8::from_str_radix(&s[i * 2..i * 2 + 2], 16).expect("checked hex");
    }
    Ok(bytes)
}

impl Policy {
    pub(crate) fn parse(text: &str) -> Result<Self, String> {
        // Use the runtime parser throughout, including its duplicate-key rejection.
        let raw = parse(text).ok_or("Malformed evidence policy")?;
        shape(
            &raw,
            &["run", "target", "start_ms", "deadline_ms", "required"],
        )?;
        let run = label(field(&raw, "run"))?;
        let target = label(field(&raw, "target"))?;
        let start = integer(&raw, "start_ms")?;
        let deadline = integer(&raw, "deadline_ms")?;
        if start > deadline {
            return Err("Inverted evidence window".into());
        }
        let Some(Value::Obj(entries)) = raw.get("required") else {
            return Err("Expected a mapping of required effects".into());
        };
        if !(1..=256).contains(&entries.len()) {
            return Err("Expected 1 to 256 required effects".into());
        }
        let mut sources = BTreeSet::new();
        let mut keys = BTreeSet::new();
        let mut required = BTreeMap::new();
        for (effect, entry) in entries {
            label(effect)?;
            shape(entry, &["source", "key", "expected"])?;
            let source = label(field(entry, "source"))?;
            let expected = label(field(entry, "expected"))?;
            let key = VerifyingKey::from_bytes(&decode(field(entry, "key"))?)
                .map_err(|_| "Invalid Ed25519 public key")?;
            // Accept only keys of the prime-order group. Implementations can
            // disagree about signatures under any other key.
            if key.is_weak() || !key.to_edwards().is_torsion_free() {
                return Err("Invalid Ed25519 public key".into());
            }
            if !sources.insert(source) || !keys.insert(key.to_bytes()) {
                return Err(
                    "Each effect needs a distinct source and valid, distinct public key".into(),
                );
            }
            required.insert(
                effect.clone(),
                Requirement {
                    source: source.into(),
                    key,
                    expected: expected.into(),
                },
            );
        }
        // Fixed-position arrays and ASCII labels have one compact wire encoding.
        let ordered: Vec<_> = required
            .iter()
            .map(|(effect, r)| json!([effect, r.source, hex(r.key.as_bytes()), r.expected]))
            .collect();
        let binding = json!([
            "sema-effect-policy-v1",
            REF,
            RULE,
            run,
            target,
            start,
            deadline,
            ordered
        ]);
        Ok(Self {
            run: run.into(),
            target: target.into(),
            start,
            deadline,
            required,
            digest: sha256(binding.to_string().as_bytes()),
        })
    }

    fn requirement(&self, effect: &str) -> Result<&Requirement, String> {
        self.required
            .get(effect)
            .ok_or_else(|| "Unknown required effect".into())
    }

    fn scope(&self, v: &Value) -> Result<(), String> {
        if field(v, "run") != self.run || field(v, "target") != self.target {
            return Err("Evidence belongs to another run or target".into());
        }
        Ok(())
    }

    fn message(&self, effect: &str, at: u64, kind: &str, value: &str) -> Result<Vec<u8>, String> {
        let r = self.requirement(effect)?;
        if !(self.start..=self.deadline).contains(&at) {
            return Err("Observation outside the evidence window".into());
        }
        if !matches!(kind, "reading" | "ack") {
            return Err("Expected a reading or ack".into());
        }
        label(value)?;
        Ok(json!([
            "sema-effect-reading-v1",
            self.digest,
            self.run,
            self.target,
            effect,
            r.source,
            at,
            kind,
            value
        ])
        .to_string()
        .into_bytes())
    }
}

/// Source-side helper. The private key stays with the sensor. There is no
/// corresponding signing tool in the agent process.
pub fn sign_reading(
    policy_json: &str,
    effect: &str,
    at_ms: u64,
    kind: &str,
    value: &str,
    key: &SigningKey,
) -> Result<Json, String> {
    let policy = Policy::parse(policy_json)?;
    let required = policy.requirement(effect)?;
    if key.verifying_key() != required.key {
        return Err("Signing key does not match the configured source".into());
    }
    let signature = key.sign(&policy.message(effect, at_ms, kind, value)?);
    Ok(json!({
        "run":policy.run,"target":policy.target,"effect":effect,"source":required.source,
        "at_ms":at_ms,"kind":kind,"value":value,"signature":hex(&signature.to_bytes())
    }))
}

#[derive(Default)]
struct Observations<'a> {
    established: BTreeSet<&'a str>,
    contradicted: BTreeSet<&'a str>,
    duplicates: BTreeSet<&'a str>,
    acknowledgements: usize,
}

fn inspect<'a>(
    policy: &Policy,
    readings: &'a [Value],
    now: u64,
) -> Result<Observations<'a>, String> {
    if !(policy.start..=policy.deadline).contains(&now) {
        return Err("The evidence window is not active".into());
    }
    if readings.len() > 1024 {
        return Err("Expected at most 1024 observations".into());
    }
    let mut seen = Observations::default();
    for (index, r) in readings.iter().enumerate() {
        shape(
            r,
            &[
                "run",
                "target",
                "effect",
                "source",
                "at_ms",
                "kind",
                "value",
                "signature",
            ],
        )?;
        policy.scope(r)?;
        let effect = field(r, "effect");
        let req = policy.requirement(effect)?;
        if field(r, "source") != req.source {
            return Err(format!("Wrong source for {effect}"));
        }
        let at = integer(r, "at_ms")?;
        if at > now {
            return Err("Future observation".into());
        }
        let kind = field(r, "kind");
        let value = field(r, "value");
        let bytes = policy.message(effect, at, kind, value)?;
        let sig = decode(field(r, "signature")).map_err(|_| "Malformed signature")?;
        req.key
            .verify_strict(&bytes, &Signature::from_bytes(&sig))
            .map_err(|_| format!("Invalid signature at reading {index} for {effect}"))?;
        if kind == "ack" {
            seen.acknowledgements += 1;
        } else if value != req.expected {
            seen.contradicted.insert(effect);
        } else if !seen.established.insert(effect) {
            seen.duplicates.insert(effect);
        }
    }
    // A conflicting reading blocks this run regardless of message order.
    seen.established.retain(|e| !seen.contradicted.contains(e));
    Ok(seen)
}

fn now_ms() -> Result<u64, String> {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|t| t.as_millis() as u64)
        .map_err(|_| "Invalid system time".into())
}

pub(crate) fn call(tool: &str, args: &Value, state: &Session) -> Answer {
    let policy = state
        .policy
        .as_ref()
        .ok_or("Set a trusted local SEMA_EVIDENCE_POLICY before using claim tools")?;
    let id = find("EffectBarrier", &state.rows).ok_or("Missing EffectBarrier")?;
    let row = &state.rows[id];
    if field(boot(row), "sema_id") != REF || field(row, "variant_sha256") != RULE {
        return Err("The local EffectBarrier binding needs a new evidence review".into());
    }
    let create = tool == "sema_create_claim";
    let claim = if create {
        args
    } else {
        let packet = args.get("packet").ok_or("Expected a claim packet")?;
        shape(
            packet,
            &[
                "schema",
                "ref",
                "variant_sha256",
                "policy_sha256",
                "run",
                "target",
                "claimed_count",
                "readings",
            ],
        )?;
        policy.scope(packet)?;
        if field(packet, "schema") != SCHEMA
            || field(packet, "ref") != REF
            || field(packet, "variant_sha256") != RULE
            || field(packet, "policy_sha256") != policy.digest
        {
            return Err("Claim does not match the local schema, card, rule or policy".into());
        }
        packet
    };
    let count = u32::try_from(integer(claim, "claimed_count")?)
        .map_err(|_| "Expected claimed_count to fit u32")?;
    let Some(original @ Value::List(readings)) = claim.get("readings") else {
        return Err("Expected a readings array".into());
    };
    let received_at = now_ms()?;
    let seen = inspect(policy, readings, received_at)?;
    if create {
        // Forward the signed evidence unchanged. No verifier status travels with it.
        let original: Json = serde_json::from_str(&original.encode()).map_err(|e| e.to_string())?;
        return Ok(json!({
            "schema":SCHEMA,"ref":REF,"variant_sha256":RULE,"policy_sha256":policy.digest,
            "run":policy.run,"target":policy.target,"claimed_count":count,"readings":original
        })
        .to_string());
    }
    let missing: Vec<_> = policy
        .required
        .keys()
        .filter(|e| {
            !seen.established.contains(e.as_str()) && !seen.contradicted.contains(e.as_str())
        })
        .collect();
    // Only eligible measurements earn credit. Invalid scope/time is a hard
    // error above. Acknowledgements are counted separately for diagnostics.
    let inputs = json!({
        "n_required_effects":policy.required.len(),
        "n_distinct_required_effects_established":seen.established.len(),
        "n_credited_from_acknowledgement":0,
        "n_credited_from_wrong_run_or_target":0,
        "n_credited_after_deadline":0,
        "n_effects_contradicted":seen.contradicted.len()
    });
    let args = parse(&json!({"inputs":inputs}).to_string()).expect("generated inputs");
    let check: Json =
        serde_json::from_str(&evaluate(state, id, &args, &[])?).map_err(|e| e.to_string())?;
    let matches = count as usize == seen.established.len();
    let pass = matches && check["predicate_result"] == true;
    let checked_at = now_ms()?;
    if !(received_at..=policy.deadline).contains(&checked_at) {
        return Err("Clock moved backwards or evidence expired during verification".into());
    }
    Ok(json!({
        "result":if pass {"PASS"} else {"FAIL"},"result_scope":"signed_observations",
        "definition_verification":check["definition_verification"],
        "ref":REF,"run":policy.run,"target":policy.target,"policy_sha256":policy.digest,
        "claimed_count":count,"claim_matches":matches,"established_count":seen.established.len(),
        "established":seen.established,"missing":missing,"contradicted":seen.contradicted,
        "duplicates":seen.duplicates,"acknowledgements":seen.acknowledgements,
        "verified_signatures":readings.len(),"checked_at_ms":checked_at,"inputs":inputs,"check":check
    })
    .to_string())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::Sema;

    fn fixture() -> (SigningKey, Json) {
        let key = SigningKey::generate(&mut rand_core::OsRng);
        let policy = json!({
            "run":"test-run","target":"gate","start_ms":10,"deadline_ms":20,
            "required":{"east":{"source":"limit-switch","key":hex(key.verifying_key().as_bytes()),"expected":"up"}}
        });
        (key, policy)
    }

    #[test]
    fn policy_rejects_ambiguous_or_shared_authority() {
        let (_, valid) = fixture();
        let other = SigningKey::generate(&mut rand_core::OsRng);
        let raw = valid.to_string();
        assert!(
            Policy::parse(&raw.replace("\"gate\"", "\"gate\",\"ta\\u0072get\":\"gate\"")).is_err()
        );
        let mut too_many = json!({});
        for i in 0..257 {
            too_many[i.to_string()] = valid["required"]["east"].clone();
        }
        let mut invalid = valid.clone();
        for required in [json!({}), too_many] {
            invalid["required"] = required;
            assert!(Policy::parse(&invalid.to_string()).is_err());
        }
        for (source, key) in [
            ("another", valid["required"]["east"]["key"].clone()),
            ("limit-switch", json!(hex(other.verifying_key().as_bytes()))),
            ("another", json!("00".repeat(32))),
        ] {
            let mut p = valid.clone();
            p["required"]["west"] = json!({"source":source,"key":key,"expected":"up"});
            assert!(Policy::parse(&p.to_string()).is_err());
        }
        assert!(sign_reading(&raw, "east", 10, "reading", "up", &other).is_err());
        for (field, bad) in [
            ("start_ms", json!(21)),
            ("deadline_ms", json!(20.0)),
            ("run", json!(" ")),
            ("now", json!(15)),
            ("target", json!(true)),
        ] {
            let mut p = valid.clone();
            p[field] = bad;
            assert!(Policy::parse(&p.to_string()).is_err());
        }
    }

    #[test]
    fn readings_and_receiver_must_both_be_in_window() {
        let (key, config) = fixture();
        let raw = config.to_string();
        let p = Policy::parse(&raw).unwrap();
        let reading = |t| sign_reading(&raw, "east", t, "reading", "up", &key);
        assert!(reading(9).is_err() && reading(21).is_err());
        for time in [10, 20] {
            let item = parse(&reading(time).unwrap().to_string()).unwrap();
            let batch = [item];
            assert_eq!(inspect(&p, &batch, time).unwrap().established.len(), 1);
            assert!(inspect(&p, &batch, time - 1).is_err());
            assert!(inspect(&p, &batch, 21).is_err());
        }
        assert!(inspect(&p, &vec![Value::Null; 1025], 15).is_err());
    }

    #[test]
    fn only_a_configured_bootstrap_session_advertises_claims() {
        let (_, config) = fixture();
        let list = r#"{"jsonrpc":"2.0","id":9,"method":"tools/list"}"#;
        let mut local = Sema::open(None).unwrap();
        let mut skills = Sema::agent_skills().unwrap();
        for s in [&mut local, &mut skills] {
            assert!(!s.rpc(list).unwrap().contains("sema_verify_claim"));
            assert!(s.call("sema_verify_claim", r#"{"packet":{}}"#).is_err());
        }
        assert!(skills.with_evidence_policy(&config.to_string()).is_err());
        let mut session = local.with_evidence_policy(&config.to_string()).unwrap();
        let advertised = session.rpc(list).unwrap();
        assert!(
            advertised.contains("sema_create_claim") && advertised.contains("sema_verify_claim")
        );
        assert!(!advertised.contains("sema_sign"));
    }
}
