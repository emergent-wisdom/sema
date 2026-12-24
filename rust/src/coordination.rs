// Coordination is local and side-effect free. The enclosing transport must
// establish who sent each observation. Never evaluate code received from peers.
use crate::json::{parse, quote, Value};
use crate::{context, evaluate, field, find, protocol, Answer};

fn agreed(args: &Value, rows: &[Value]) -> Result<(Vec<usize>, String), String> {
    let proposal = args.get("context").ok_or("Expected a complete proposal")?;
    let result = context::verify(proposal, rows)?;
    let v = parse(&result).ok_or("Bad context reply")?;
    if field(&v, "verdict") != "PROCEED"
        || !matches!(v.get("variant_checked"), Some(Value::Bool(true)))
    {
        // The reason tells a replaced ID from an unknown one.
        return Err(format!(
            "The full semantic and variant context must agree. {}",
            field(&v, "reason")
        ));
    }
    let Some(Value::List(patterns)) = v.get("patterns") else {
        return Err("Missing patterns".to_string());
    };
    if patterns.is_empty() {
        return Err("At least one check is required".to_string());
    }
    let mut ids = Vec::new();
    for pattern in patterns {
        ids.push(protocol::resolve(
            pattern.text().ok_or("Missing pattern")?,
            rows,
        )?);
    }
    Ok((ids, field(&v, "variant_hash").to_string()))
}

pub fn coordinate(args: &Value, state: &crate::session::Session) -> Answer {
    let rows = &state.rows;
    let (ids, digest) = agreed(args, rows)?;
    let Some(Value::Obj(observations)) = args.get("observations") else {
        return Err("Expected observations".to_string());
    };
    if observations.len() != ids.len() {
        return Err("Expected one input object per agreed card".to_string());
    }
    let mut reports = Vec::new();
    let mut ok = true;
    for &id in &ids {
        let handle = field(&rows[id], "handle");
        let entry = observations
            .iter()
            .find(|pair| pair.0 == handle)
            .ok_or("Missing an agreed card")?;
        let inputs = Value::Obj(vec![("inputs".to_string(), entry.1.clone())]);
        let result = evaluate(state, id, &inputs, &ids)?;
        let value = parse(&result).ok_or("Bad evaluation reply")?;
        ok = ok && matches!(value.get("predicate_result"), Some(Value::Bool(true)));
        reports.push(result);
    }
    let outcome = if ok { "PASS" } else { "FAIL" };
    Ok(format!(
        "{{\"result\":{},\"result_scope\":\"predicate_only\",\"definition_verification\":\"incomplete\",\"message\":\"PASS and FAIL refer to the named predicates. Check each definition, evidence and required dependencies. Hold any action that still lacks a required check.\",\"variant_hash\":{},\"checks\":[{}]}}",
        quote(outcome),
        quote(&digest),
        reports.join(",")
    ))
}

fn number(args: &Value, key: &str) -> Result<u32, String> {
    if let Some(Value::Num(n)) = args.get(key) {
        if let Ok(value) = n.parse::<u32>() {
            return Ok(value);
        }
    }
    Err(format!("Expected unsigned 32-bit integer for {}", key))
}

// A single closed binary poll. First on-time ballot in the supplied event
// order wins. The operator supplies an authenticated roster and event log.
pub fn tally(args: &Value, rows: &[Value]) -> Answer {
    let (ids, digest) = agreed(args, rows)?;
    if ids.len() != 3 {
        return Err("Expected exactly Ballot, Quorum and Vote".to_string());
    }
    for handle in ["Ballot", "Quorum", "Vote"] {
        let i = find(handle, rows).ok_or("Missing poll card")?;
        if !ids.contains(&i) {
            return Err("Poll context mismatch".to_string());
        }
    }
    let threshold = number(args, "k")?;
    let deadline = number(args, "deadline")?;
    let closed = number(args, "closed_at")?;
    if closed < deadline {
        return Err("Poll is still open".to_string());
    }
    let Some(Value::List(members)) = args.get("members") else {
        return Err("Expected members".to_string());
    };
    if members.len() < 3
        || members.len() > 100
        || threshold == 0
        || threshold > members.len() as u32
    {
        return Err("Invalid roster size or threshold".to_string());
    }
    let mut names = Vec::new();
    for m in members {
        let h = m.text().ok_or("Expected member ID")?;
        if h.is_empty() || h.trim() != h || names.contains(&h) {
            return Err("Empty, padded or duplicate member".to_string());
        }
        names.push(h);
    }
    let Some(Value::List(events)) = args.get("ballots") else {
        return Err("Expected ballots".to_string());
    };
    let mut choices = vec![None; names.len()];
    let mut last = 0;
    for event in events {
        if !matches!(event, Value::Obj(fields) if fields.len() == 3) {
            return Err("A ballot needs exactly voter, at and support".into());
        }
        let voter = field(event, "voter");
        let arrival = number(event, "at")?;
        if voter.is_empty() || arrival < last || arrival > closed {
            return Err("Invalid ballot or event order".to_string());
        }
        last = arrival;
        let Some(Value::Bool(support)) = event.get("support") else {
            return Err("Missing binary choice".to_string());
        };
        if let Some(i) = names.iter().position(|name| *name == voter) {
            // Only a first timely cast fills an empty slot. Later events
            // never edit it. Authentication of the input log stays external.
            let first_cast = choices[i].is_none();
            if !first_cast || arrival > deadline {
                continue;
            }
            if !crate::rules::bootstrap::check_ballot(
                if *support { 1 } else { 0 },
                2,
                1,
                false,
                false,
                0,
                0,
                first_cast,
            ) {
                return Err("Ballot did not satisfy its rule".to_string());
            }
            choices[i] = Some(*support);
        }
    }
    let mut ayes = 0u32;
    let mut nays = 0u32;
    for vote in choices {
        match vote {
            Some(true) => ayes += 1,
            Some(false) => nays += 1,
            None => {}
        }
    }
    let n = members.len() as u32;
    let quorum = crate::rules::bootstrap::check_quorum(n, threshold, threshold, ayes + nays);
    let approve = crate::rules::bootstrap::check_vote(n, threshold, ayes, nays);
    let outcome = if !quorum {
        "NO_QUORUM"
    } else if approve {
        "APPROVE"
    } else {
        "REJECT"
    };
    Ok(format!("{{\"outcome\":{},\"ayes\":{},\"nays\":{},\"ignored\":{},\"variant_hash\":{},\"roster_authenticated_here\":false}}",
        quote(outcome),ayes,nays,events.len()-((ayes+nays) as usize),quote(&digest)))
}
