use sema_native::{Sema, BOOTSTRAP_COUNT};
use serde_json::{json, Value};
use std::process::Command;

fn call(sema: &mut Sema, name: &str, args: Value) -> Value {
    let reply = sema
        .call(name, &args.to_string())
        .unwrap_or_else(|e| panic!("{name}: {e}"));
    serde_json::from_str(&reply).unwrap()
}

fn rejects(sema: &mut Sema, name: &str, args: Value) {
    assert!(
        sema.call(name, &args.to_string()).is_err(),
        "{name} accepted {args}"
    );
}

#[test]
fn demo_runs_two_agents_and_recovers_from_a_rule_disagreement() {
    let output = Command::new(env!("CARGO_BIN_EXE_sema"))
        .arg("demo")
        .output()
        .unwrap();
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let log = String::from_utf8(output.stdout).unwrap();
    for milestone in [
        "Two local agents",
        "617 cards",
        "1234 examples",
        "CONTRACT_MISMATCH",
        "Refused to tally",
        "APPROVE",
    ] {
        assert!(log.contains(milestone), "Missing {milestone} in {log}");
    }
}

#[test]
fn search_summaries_reset_and_resolution_respects_depth() {
    let mut s = Sema::open(None).unwrap();
    assert_eq!(BOOTSTRAP_COUNT, 617);
    assert_eq!(
        call(&mut s, "sema_stats", json!({}))["total_patterns"],
        BOOTSTRAP_COUNT
    );
    let query = json!({"query":"Vote", "layer":"Society", "limit":1});
    let first = call(&mut s, "sema_search", query.clone());
    assert_eq!(first.as_array().unwrap().len(), 1);
    assert_eq!(first[0]["handle"], "Vote");
    assert_eq!(call(&mut s, "sema_search", query.clone())[0]["_seen"], true);
    call(&mut s, "sema_reset_session", json!({}));
    assert_eq!(call(&mut s, "sema_search", query), first);
    rejects(&mut s, "sema_search", json!({"query":"  "}));
    for depth in [0, 1] {
        let result = call(
            &mut s,
            "sema_resolve",
            json!({"handle":"Vote","depth":depth}),
        );
        assert_eq!(result["patterns"]["Quorum"].is_object(), depth == 1);
    }
}

#[test]
fn invalid_rpc_and_notifications_cannot_mint() {
    let mut s = Sema::open(None).unwrap();
    for (line, code) in [
        ("{", -32700),
        (r#"{"jsonrpc":"2.0","id":true,"method":"ping"}"#, -32600),
        (r#"{"jsonrpc":"2.0","id":1,"method":"absent"}"#, -32601),
        (
            r#"{"jsonrpc":"2.0","id":2,"method":"tools/call","params":[]}"#,
            -32602,
        ),
    ] {
        let reply: Value = serde_json::from_str(&s.rpc(line).unwrap()).unwrap();
        assert_eq!(reply["error"]["code"], code);
    }
    let args = json!({"card":{
        "handle":"NotificationProbe", "mechanism":"Record a request.",
        "_meta":{"path":["Infrastructure","Primitives"],"ring":2,"tier":3}
    }});
    assert_eq!(call(&mut s, "sema_validate", args.clone())["valid"], true);
    let notice = json!({"jsonrpc":"2.0","method":"tools/call",
        "params":{"name":"sema_mint","arguments":args}});
    assert!(s.rpc(&notice.to_string()).is_none());
    rejects(&mut s, "sema_lookup", json!({"ref":"NotificationProbe"}));
}

#[test]
fn typed_inputs_distinguish_rejected_evidence_from_bad_requests() {
    let mut s = Sema::open(None).unwrap();
    let mut args = json!({"ref":"ExpiringToken","inputs":{
        "n_added_capabilities":0,"n_now":u32::MAX,"n_expiry":u32::MAX,
        "n_active_capabilities":1,"previously_expired":false
    }});
    for expired in [false, true] {
        args["inputs"]["previously_expired"] = json!(expired);
        let checked = call(&mut s, "sema_check", args.clone());
        assert_eq!(checked["predicate_result"], !expired);
    }
    for value in [json!(-1), json!(1.0), json!(true), json!(4_294_967_296_u64)] {
        let mut bad = args.clone();
        bad["inputs"]["n_now"] = value;
        rejects(&mut s, "sema_check", bad);
    }
    args["inputs"]["previously_expired"] = json!(1);
    rejects(&mut s, "sema_check", args);
}

#[test]
fn a_matching_handle_does_not_override_an_identity_disagreement() {
    let mut s = Sema::open(None).unwrap();
    let mut card = call(&mut s, "sema_lookup", json!({"ref":"Vote"}));
    let stale = json!({"ref":card["sema_id"],"your_hash":"0".repeat(64)});
    assert_eq!(call(&mut s, "sema_handshake", stale)["verdict"], "HALT");
    let body = card["mechanism"].as_str().unwrap();
    card["mechanism"] = json!(format!("{body} Require unanimous approval."));
    let candidate = json!({"card":card}).to_string();
    assert!(s
        .call("sema_validate", &candidate)
        .unwrap_err()
        .contains("sema_id"));
    rejects(&mut s, "sema_lookup", json!({"ref":"Vote#0000"}));
}

#[test]
fn coordination_requires_every_binding_and_every_observation() {
    let mut s = Sema::open(None).unwrap();
    let context = call(&mut s, "sema_propose_context", json!({"refs":["Quorum"]}));
    let inputs = json!({"n_members":3,"n_initial_k":2,"n_current_k":2,"n_participants":2});
    let mut batch = json!({"context":context,"observations":{"Quorum":inputs}});
    assert_eq!(
        call(&mut s, "sema_coordinate", batch.clone())["result"],
        "PASS"
    );
    for observations in [
        json!({}),
        json!({"Vote":inputs}),
        json!({"Vote":{},"Quorum":inputs}),
    ] {
        rejects(
            &mut s,
            "sema_coordinate",
            json!({"context":context,"observations":observations}),
        );
    }
    batch["context"]["bindings"][0][1] = json!("0".repeat(64));
    let result = call(
        &mut s,
        "sema_verify_context",
        json!({"context":batch["context"]}),
    );
    assert_eq!(result["verdict"], "HALT");
    assert_eq!(result["variant_checked"], false);
    rejects(&mut s, "sema_coordinate", batch);
}

#[test]
fn closed_poll_rejects_ties_and_distinguishes_invalid_events_from_late_votes() {
    let mut s = Sema::open(None).unwrap();
    let context = call(
        &mut s,
        "sema_propose_context",
        json!({"refs":["Ballot","Quorum","Vote"]}),
    );
    let poll = json!({"context":context, "members":["a","b","c"], "k":2,
    "deadline":10, "closed_at":11, "ballots":[
        {"voter":"a","support":true,"at":3},
        {"voter":"b","support":false,"at":10},
        {"voter":"c","support":true,"at":11}
    ]});
    let tie = call(&mut s, "sema_tally", poll.clone());
    assert_eq!(tie["outcome"], "REJECT");
    assert_eq!(tie["ignored"], 1);
    let mut insufficient = poll.clone();
    insufficient["k"] = json!(3);
    assert_eq!(
        call(&mut s, "sema_tally", insufficient)["outcome"],
        "NO_QUORUM"
    );
    for (key, value) in [
        ("closed_at", json!(9)),
        ("k", json!(0)),
        ("k", json!(4)),
        ("members", json!(["a", "b", "b"])),
    ] {
        let mut bad = poll.clone();
        bad[key] = value;
        rejects(&mut s, "sema_tally", bad);
    }
    for at in [2, 12] {
        let mut bad = poll.clone();
        bad["ballots"][2]["at"] = json!(at);
        rejects(&mut s, "sema_tally", bad);
    }
}

#[test]
fn misspelled_optional_arguments_cannot_silently_weaken_a_check() {
    let mut s = Sema::open(None).unwrap();
    let card = call(&mut s, "sema_lookup", json!({"ref":"Quorum"}));
    let args = json!({"ref":card["sema_id"],"mode":"strict",
        "your_canonicalization":3,"your_varient":"0".repeat(64)});
    rejects(&mut s, "sema_handshake", args.clone());
    let request = json!({"jsonrpc":"2.0","id":9,"method":"tools/call",
        "params":{"name":"sema_handshake","arguments":args}});
    let reply: Value = serde_json::from_str(&s.rpc(&request.to_string()).unwrap()).unwrap();
    assert_eq!(reply["result"]["isError"], true);
    assert!(reply["result"]["content"][0]["text"]
        .as_str()
        .unwrap()
        .contains("your_varient"));
}

#[test]
fn every_three_member_poll_respects_quorum_and_strict_majority() {
    let mut s = Sema::open(None).unwrap();
    let context = call(
        &mut s,
        "sema_propose_context",
        json!({"refs":["Quorum","Ballot","Vote"]}),
    );
    let members = ["Ada", "Ben", "Cy"];
    for k in 1..=3 {
        for mut pattern in 0..27 {
            let mut ballots = Vec::new();
            let mut yes = 0;
            for member in members {
                let vote = pattern % 3;
                pattern /= 3;
                if vote != 0 {
                    yes += usize::from(vote == 2);
                    ballots.push(json!({"voter":member,"at":5,"support":vote == 2}));
                }
            }
            let expected = if ballots.len() < k {
                "NO_QUORUM"
            } else if 2 * yes > ballots.len() {
                "APPROVE"
            } else {
                "REJECT"
            };
            let poll = json!({"context":context,"members":members,"k":k,"ballots":ballots,
                "deadline":10,"closed_at":12});
            assert_eq!(call(&mut s, "sema_tally", poll)["outcome"], expected);
        }
    }
}

#[test]
fn context_and_lookup_use_the_same_reference_parser() {
    let mut s = Sema::open(None).unwrap();
    let card = call(&mut s, "sema_lookup", json!({"ref":"Vote"}));
    let full = card["sema_id"].as_str().unwrap();
    let alternative = format!(" {} ", full.replace("mh:SHA-256:", "mh:sha-256:"));
    let expected = call(&mut s, "sema_propose_context", json!({"refs":["Vote"]}));
    for reference in [" Vote ", &alternative] {
        assert_eq!(call(&mut s, "sema_lookup", json!({"ref":reference})), card);
        assert_eq!(
            call(&mut s, "sema_propose_context", json!({"refs":[reference]})),
            expected
        );
    }
    for bad in ["Vote#", "Vote#invalid"] {
        rejects(&mut s, "sema_lookup", json!({"ref":bad}));
        assert_eq!(
            call(&mut s, "sema_propose_context", json!({"refs":[bad]}))["verdict"],
            "HALT"
        );
    }
}

#[test]
fn new_mints_reject_legacy_parents_and_canonically_blank_text() {
    let mut s = Sema::open(None).unwrap();
    let mut card = json!({"handle":"DraftProbe","mechanism":"Record the request.",
        "_meta":{"path":["Mind","Memory"],"ring":0,"tier":0}});
    card["derived_from"] = json!("historical identifier");
    assert_eq!(
        call(&mut s, "sema_validate", json!({"card":card}))["valid"],
        true
    );
    rejects(&mut s, "sema_mint", json!({"card":card}));
    card.as_object_mut().unwrap().remove("derived_from");
    card["postconditions"] = json!(["\u{001f}"]);
    rejects(&mut s, "sema_validate", json!({"card":card}));
    card.as_object_mut().unwrap().remove("postconditions");
    card["mechanism"] = json!(" \u{001c} ");
    rejects(&mut s, "sema_validate", json!({"card":card}));
}
