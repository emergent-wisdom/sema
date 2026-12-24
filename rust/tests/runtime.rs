use sema_native::{Sema, AGENT_SKILLS_COUNT, BOOTSTRAP_COUNT};
use serde_json::{json, Value};
use std::io::Write;
use std::process::{Command, Stdio};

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

fn predicate(s: &mut Sema, handle: &str, inputs: &Value) -> bool {
    let result = call(s, "sema_check", json!({"ref":handle,"inputs":inputs}));
    result["predicate_result"].as_bool().unwrap()
}

fn in_order(log: &str, steps: &[&str]) {
    let mut remaining = log;
    for step in steps {
        remaining = remaining
            .split_once(step)
            .unwrap_or_else(|| panic!("Missing or out-of-order {step} in {log}"))
            .1;
    }
}

#[test]
fn the_first_demo_finds_the_lost_sentence_and_waits_for_the_owner() {
    let folder = std::env::temp_dir().join(format!("sema-demo-{}", std::process::id()));
    std::fs::create_dir(&folder).unwrap();
    // A newcomer has no toolchain, settings or workspace for the demo to lean on.
    let output = Command::new(env!("CARGO_BIN_EXE_sema"))
        .arg("demo")
        .env_clear()
        .current_dir(&folder)
        .output()
        .unwrap();
    std::fs::remove_dir(&folder).expect("The demo left a file behind");
    assert!(
        output.status.success() && output.stderr.is_empty(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let log = String::from_utf8(output.stdout).unwrap();
    in_order(
        &log,
        &[
            "No AI model is running",
            "requires the owner's approval. It hasn't arrived",
            "Its ID is a hash of the definition",
            "Its text gives a different one",
            "I found the original in my own library",
            "lost one sentence",
            "Any separate requirement for explicit approval still applies.",
            "Both hold the agreed definition. No executable rule was checked",
            "HOLD",
            "No files were moved",
        ],
    );
    let ids: Vec<_> = log
        .split_whitespace()
        .filter(|word| word.starts_with("sema:ObjectionWindow#mh:SHA-256:"))
        .collect();
    let mut sema = Sema::open(None).unwrap();
    let card = call(&mut sema, "sema_lookup", json!({"ref":"ObjectionWindow"}));
    assert_eq!(ids.len(), 2, "{log}");
    assert_eq!(card["sema_id"], ids[0]);
    assert_ne!(card["sema_id"], ids[1]);
    assert!(!log.contains("PASS") && !log.contains("Rattle") && !log.contains("Claims"));
}

#[test]
fn unknown_demo_and_server_arguments_start_nothing() {
    for args in [
        &["demo", "unknown"][..],
        &["demo", "library", "extra"],
        &["demo", "--with-claims"],
        &["--library", "agent-skills", "demo", "library"],
        &["--workspace", ".", "demo"],
        &["--workspace", ".", "demo", "library"],
        &["mcp", "--with-claim"],
        &["mcp", "--with-claims", "extra"],
        &["--library", "agent-skills", "mcp", "--with-claims"],
    ] {
        let output = Command::new(env!("CARGO_BIN_EXE_sema"))
            .args(args)
            .stdin(Stdio::null())
            .output()
            .unwrap();
        assert!(!output.status.success(), "unexpected success for {args:?}");
        assert!(output.stdout.is_empty() && !output.stderr.is_empty());
    }
}

#[test]
fn a_reader_that_stops_early_is_no_failure() {
    for args in [&["demo"][..], &["--library", "claims", "list"]] {
        let mut child = Command::new(env!("CARGO_BIN_EXE_sema"))
            .args(args)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        // `sema demo | head -1` closes the pipe like this.
        drop(child.stdout.take());
        let output = child.wait_with_output().unwrap();
        assert!(
            output.status.success() && output.stderr.is_empty(),
            "{args:?}: {}",
            String::from_utf8_lossy(&output.stderr)
        );
    }
}

#[test]
fn a_line_that_is_not_utf8_gets_an_answer_and_the_server_goes_on() {
    let mut child = Command::new(env!("CARGO_BIN_EXE_sema"))
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let lines = b"{\"text\":\"caf\xe9\"}\n{\"jsonrpc\":\"2.0\",\"id\":5,\"method\":\"ping\"}\n";
    child.stdin.take().unwrap().write_all(lines).unwrap();
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    let replies: Vec<Value> = String::from_utf8(output.stdout)
        .unwrap()
        .lines()
        .map(|line| serde_json::from_str(line).unwrap())
        .collect();
    assert_eq!(replies[0]["error"]["code"], -32700);
    assert_eq!(replies[1]["id"], 5);
}

#[test]
fn both_demos_check_the_full_library_and_detect_a_rule_disagreement() {
    for (options, count) in [
        (&["demo", "library"][..], BOOTSTRAP_COUNT),
        (
            &["--library", "agent-skills", "demo"][..],
            AGENT_SKILLS_COUNT,
        ),
    ] {
        let output = Command::new(env!("CARGO_BIN_EXE_sema"))
            .args(options)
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
            &format!("{count} cards"),
            &format!("{} examples", count * 2),
            "CONTRACT_MISMATCH",
        ] {
            assert!(log.contains(milestone), "Missing {milestone} in {log}");
        }
        if count == BOOTSTRAP_COUNT {
            assert!(log.contains("The Fourth Clamp") && log.contains("4/4 confirmed"));
            assert!(log.contains("Refused to tally") && log.contains("APPROVE"));
            assert!(log.contains("TargetBinding") && log.contains("workspace 8"));
            assert!(log.contains("EffectBarrier") && log.contains("A B C C"));
        } else {
            assert!(!log.contains("The Fourth Clamp"));
            assert!(
                log.contains("HALT") && !log.contains("tally") && !log.contains("TargetBinding")
            );
        }
    }
}

#[test]
fn fourth_clamp_demo_recounts_the_evidence_before_towing() {
    let output = Command::new(env!("CARGO_BIN_EXE_sema"))
        .args(["demo", "fourth-clamp"])
        .env(
            "SEMA_EVIDENCE_POLICY",
            "the demo must use its own simulated dock",
        )
        .output()
        .unwrap();
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let log = String::from_utf8(output.stdout).unwrap();
    let steps = [
        "Two local agents",
        "The Fourth Clamp",
        "Simulated sensors",
        "Rattle rule",
        "EffectBarrier accepts the reported count",
        "EffectsCountedOnce is supported by the reported numbers alone",
        "A B C C",
        "HOLD",
        "3/4 confirmed",
        "Three distinct readings contradict the claim",
        "Show me the one from D.",
        "signature fails",
        "A B C D",
        "Permission to act is separate",
        "PASS",
        "4/4 confirmed",
    ];
    in_order(&log, &steps);
    assert!(!log.contains("tally") && !log.contains("CONTRACT_MISMATCH"));
    let skills = Command::new(env!("CARGO_BIN_EXE_sema"))
        .args(["--library", "agent-skills", "demo", "fourth-clamp"])
        .output()
        .unwrap();
    assert!(!skills.status.success());
    assert!(String::from_utf8_lossy(&skills.stderr).contains("requires Bootstrap"));
}

#[test]
fn fourth_clamp_requires_an_explicit_rattle_peer_and_never_falls_back() {
    let exe = env!("CARGO_BIN_EXE_sema");
    for args in [
        vec!["demo", "fourth-clamp", "--rattle"],
        vec!["demo", "fourth-clamp", "--rattle", ""],
        vec!["demo", "fourth-clamp", "--rattle", exe],
        vec!["demo", "fourth-clamp", "--rattle", exe, "extra"],
        vec!["demo", "--rattle", exe],
        vec![
            "--library",
            "agent-skills",
            "demo",
            "fourth-clamp",
            "--rattle",
            exe,
        ],
        vec!["--workspace", ".", "demo", "fourth-clamp", "--rattle", exe],
    ] {
        let output = Command::new(exe).args(&args).output().unwrap();
        assert!(!output.status.success(), "unexpected success for {args:?}");
        assert!(output.stdout.is_empty(), "unexpected demo for {args:?}");
    }
}

#[test]
fn selected_libraries_have_independent_rules_and_contexts() {
    let mut bootstrap = Sema::open(None).unwrap();
    let mut skills = Sema::agent_skills().unwrap();
    assert_eq!(AGENT_SKILLS_COUNT, 184);
    let status = call(&mut skills, "sema_use", json!({}));
    assert_eq!(status["source"], "agent-skills");
    assert_eq!(status["compiled"], AGENT_SKILLS_COUNT);
    assert_eq!(status["uncompiled"], 0);
    assert_eq!(status["mint_enabled"], false);
    rejects(&mut skills, "sema_use", json!({"default":true}));
    let list: Value = serde_json::from_str(
        &skills
            .rpc(r#"{"jsonrpc":"2.0","id":9,"method":"tools/list"}"#)
            .unwrap(),
    )
    .unwrap();
    let tools: Vec<_> = list["result"]["tools"]
        .as_array()
        .unwrap()
        .iter()
        .map(|t| t["name"].as_str().unwrap())
        .collect();
    for available in [
        "sema_check",
        "sema_variant",
        "sema_coordinate",
        "sema_coverage",
    ] {
        assert!(tools.contains(&available));
    }
    for unavailable in ["sema_tally", "sema_mint"] {
        assert!(!tools.contains(&unavailable));
    }
    let base_root = call(&mut bootstrap, "sema_root", json!({}));
    let skill_root = call(&mut skills, "sema_root", json!({}));
    let digest = &skill_root["variant_catalog_sha256"];
    assert_eq!(digest.as_str().unwrap().len(), 64);
    assert_ne!(base_root["variant_catalog_sha256"], *digest);
    let mut args = json!({"ref":"catalog","mode":"strict","your_canonicalization":3,
        "your_scheme":skill_root["catalog_root_scheme"],"your_hash":skill_root["catalog_root"],
        "your_variant":base_root["variant_catalog_sha256"]});
    assert_eq!(
        call(&mut skills, "sema_handshake", args.clone())["verdict"],
        "CONTRACT_MISMATCH"
    );
    args["your_variant"] = digest.clone();
    assert_eq!(
        call(&mut skills, "sema_handshake", args)["variant_checked"],
        true
    );
    let skill = "BehaviorTestSlices";
    let card = call(&mut skills, "sema_lookup", json!({"ref":skill}));
    assert_eq!(card["sema_ref"], "BehaviorTestSlices#2255");
    let reviews = call(&mut skills, "sema_coverage", json!({"ref":skill,"depth":1}));
    assert_eq!(reviews["count"], 3);
    assert_eq!(
        reviews["records"][skill]["clauses"][2]["path"],
        "/failure_modes/0"
    );
    assert_eq!(reviews["records"][skill]["clauses"][2]["status"], "partial");
    assert_eq!(
        reviews["records"]["DeepModuleDesign"]["handle"],
        "DeepModuleDesign"
    );
    rejects(&mut skills, "sema_coverage", json!({"ref":"Think"}));
    rejects(&mut bootstrap, "sema_coverage", json!({"ref":skill}));
    rejects(
        &mut skills,
        "sema_coverage",
        json!({"ref":"BehaviorTestSlices#aaaa"}),
    );
    let proposal = call(&mut skills, "sema_propose_context", json!({"refs":[skill]}));
    let poll = call(
        &mut bootstrap,
        "sema_propose_context",
        json!({"refs":["Quorum","Ballot","Vote"]}),
    );
    for (server, context) in [(&mut bootstrap, proposal), (&mut skills, poll)] {
        let verified = call(server, "sema_verify_context", json!({"context":context}));
        assert_eq!(verified["verdict"], "HALT");
        assert_eq!(verified["variant_checked"], false);
        rejects(
            server,
            "sema_coordinate",
            json!({"context":context,"observations":{}}),
        );
    }
}

#[test]
fn coverage_is_discoverable_and_rejects_bad_depths_and_stale_references() {
    let mut s = Sema::open(None).unwrap();
    let tools: Value = serde_json::from_str(
        &s.rpc(r#"{"jsonrpc":"2.0","id":1,"method":"tools/list"}"#)
            .unwrap(),
    )
    .unwrap();
    let schema = &tools["result"]["tools"]
        .as_array()
        .unwrap()
        .iter()
        .find(|t| t["name"] == "sema_coverage")
        .unwrap()["inputSchema"];
    assert_eq!(schema["required"], json!(["ref"]));
    assert_eq!(schema["properties"]["depth"]["minimum"], 0);
    for depth in [json!(-1), json!(1.5), json!(true), json!("1"), Value::Null] {
        rejects(
            &mut s,
            "sema_coverage",
            json!({"ref":"Think","depth":depth}),
        );
    }
    for reference in ["UnknownCoverageCard", "Think#", "Think#0000"] {
        rejects(&mut s, "sema_coverage", json!({"ref":reference}));
    }
    let response = Command::new(env!("CARGO_BIN_EXE_sema"))
        .args(["coverage", "Think"])
        .output()
        .unwrap();
    assert!(response.status.success());
    let cli: Value = serde_json::from_slice(&response.stdout).unwrap();
    assert_eq!(cli, call(&mut s, "sema_coverage", json!({"ref":"Think"})));
    assert_eq!(cli["count"], 1);
    assert_eq!(
        cli["records"]["Think"]["dependencies"]
            .as_array()
            .unwrap()
            .len(),
        2
    );
}

#[test]
fn a_named_dependency_runs_its_own_check_and_the_others_stay_separate() {
    let mut s = Sema::open(None).unwrap();
    let context = call(
        &mut s,
        "sema_propose_context",
        json!({"refs":["Vote","Quorum"]}),
    );
    assert!(context.get("coverage").is_none());
    let mut annotated = context.clone();
    annotated["coverage"] = json!({});
    assert_eq!(
        call(&mut s, "sema_verify_context", json!({"context":annotated}))["verdict"],
        "HALT"
    );
    for (count, verdict) in [(3, "PASS"), (1, "FAIL")] {
        let args = json!({"context":context,"observations":{
            "Vote":{"n_members":3,"n_k":2,"n_ayes":2,"n_nays":1},
            "Quorum":{"n_members":3,"n_initial_k":2,"n_current_k":2,"n_participants":count}
        }});
        let report = call(&mut s, "sema_coordinate", args);
        assert_eq!(report["result"], verdict);
        assert_eq!(report["result_scope"], "predicate_only");
        let checks = &report["checks"];
        assert_eq!(checks[0]["handle"], "Quorum");
        assert_eq!(checks[0]["predicate_result"], count >= 2);
        assert_eq!(checks[1]["handle"], "Vote");
        assert_eq!(checks[1]["predicate_result"], true);
        assert_eq!(
            checks[1]["direct_dependencies"],
            json!({
                "included":["Quorum"],"separate":["Aggregate","Ballot","Break","Elect","System"]
            })
        );
    }
}

#[test]
fn a_minted_card_cannot_borrow_a_skill_rule_by_handle() {
    let mut bootstrap = Sema::open(None).unwrap();
    let mut skills = Sema::agent_skills().unwrap();
    let name = "AdCreativeTestBrief";
    let rule = call(&mut skills, "sema_variant", json!({"ref":name}));
    let card = json!({"handle":name, "mechanism":"Record an observation.",
        "_meta":{"path":["Infrastructure","Primitives"],"ring":2,"tier":3}});
    rejects(&mut skills, "sema_mint", json!({"card":card}));
    let minted = call(&mut bootstrap, "sema_mint", json!({"card":card}));
    assert_eq!(minted["compiled"], false);
    assert!(call(&mut bootstrap, "sema_root", json!({}))["variant_catalog_sha256"].is_null());
    let args = json!({"ref":minted["sema_id"],"mode":"strict","your_canonicalization":3,"your_variant":rule["variant_sha256"]});
    assert_eq!(
        call(&mut bootstrap, "sema_handshake", args)["verdict"],
        "HALT"
    );
    assert_eq!(
        call(
            &mut bootstrap,
            "sema_propose_context",
            json!({"refs":[name]})
        )["verdict"],
        "HALT"
    );
    rejects(&mut bootstrap, "sema_variant", json!({"ref":name}));
    rejects(
        &mut bootstrap,
        "sema_check",
        json!({"ref":name,"inputs":{}}),
    );
}

#[test]
fn generalized_workflows_check_each_reported_boundary() {
    let mut s = Sema::open(None).unwrap();
    let mut check = |handle: &str, inputs: Value, failures: &[Value]| {
        let run = |s: &mut Sema, values: &Value| {
            let result = call(s, "sema_check", json!({"ref":handle,"inputs":values}));
            assert_eq!(result["kind"], "assisted");
            result["predicate_result"].as_bool().unwrap()
        };
        assert!(run(&mut s, &inputs), "{handle} rejected {inputs}");
        for change in failures {
            let mut observed = inputs.clone();
            for (field, value) in change.as_object().unwrap() {
                observed[field] = value.clone();
            }
            assert!(!run(&mut s, &observed), "{handle} accepted {observed}");
        }
    };
    check(
        "DependencyOrderedInterview",
        json!({"n_questions_asked":2, "n_asked_with_unsettled_prerequisite":0,
            "n_asked_depending_on_same_round":0, "n_outcomes_recorded":2,
            "n_affected_answers_set_aside":0, "n_affected_answers":0}),
        &[
            json!({"n_questions_asked":0,"n_outcomes_recorded":0}),
            json!({"n_asked_with_unsettled_prerequisite":1}),
            json!({"n_asked_depending_on_same_round":1}),
            json!({"n_outcomes_recorded":1}),
            json!({"n_affected_answers":1}),
            json!({"n_affected_answers_set_aside":1}),
        ],
    );
    check(
        "FreshReaderTest",
        json!({"n_required_questions":1, "n_credited_before_hint":1,
            "n_result_version_id":7,"n_registered_version_id":7,
            "n_reader_prior_exposures":0,"standards_recorded_before_reading":true}),
        &[
            json!({"n_required_questions":0,"n_credited_before_hint":0}),
            json!({"n_credited_before_hint":0}),
            json!({"n_credited_before_hint":2}),
            json!({"n_result_version_id":8}),
            json!({"n_reader_prior_exposures":1}),
            json!({"standards_recorded_before_reading":false}),
        ],
    );
    // A report can account for every case even when every activation was wrong.
    check(
        "SelectiveAidEvaluation",
        json!({"n_comparison_cases":1, "n_cases_assessed_both_ways":1,
            "n_required_cases":2, "n_excluded_cases":3,
            "n_required_cases_observed":2, "n_excluded_cases_observed":3,
            "plan_fixed_before_results":true,"activation_cases_held_out_from_tuning":true,
            "n_missed":2, "n_unwanted":3}),
        &[
            json!({"n_comparison_cases":0,"n_cases_assessed_both_ways":0}),
            json!({"n_cases_assessed_both_ways":0}),
            json!({"n_required_cases":0,"n_required_cases_observed":0,"n_missed":0}),
            json!({"n_excluded_cases":0,"n_excluded_cases_observed":0,"n_unwanted":0}),
            json!({"n_required_cases_observed":1}),
            json!({"n_excluded_cases_observed":2}),
            json!({"plan_fixed_before_results":false}),
            json!({"activation_cases_held_out_from_tuning":false}),
            json!({"n_missed":3}),
            json!({"n_unwanted":4}),
        ],
    );
}

#[test]
fn effect_barrier_rejects_missing_or_ineligible_evidence() {
    let mut s = Sema::open(None).unwrap();
    let inputs = json!({
        "n_required_effects":4, "n_distinct_required_effects_established":4,
        "n_credited_from_acknowledgement":0, "n_credited_from_wrong_run_or_target":0,
        "n_credited_after_deadline":0, "n_effects_contradicted":0
    });
    let mut check = |values: &Value| predicate(&mut s, "EffectBarrier", values);
    assert!(check(&inputs));
    for (field, count) in [
        ("n_distinct_required_effects_established", 3),
        ("n_distinct_required_effects_established", 5),
        ("n_credited_from_acknowledgement", 1),
        ("n_credited_from_wrong_run_or_target", 1),
        ("n_credited_after_deadline", 1),
        ("n_effects_contradicted", 1),
    ] {
        let mut changed = inputs.clone();
        changed[field] = json!(count);
        assert!(!check(&changed), "accepted {changed}");
    }
    let mut empty = inputs;
    empty["n_required_effects"] = json!(0);
    empty["n_distinct_required_effects_established"] = json!(0);
    assert!(!check(&empty));
}

#[test]
fn coverage_requires_distinct_pairs_even_when_every_scenario_is_reported_met() {
    let mut s = Sema::open(None).unwrap();
    for (credited, unique, reached, minimum, expected) in [
        (0, 0, 0, 3, false),
        (2, 2, 2, 3, false),
        (3, 2, 3, 3, false), // duplicate credit
        (4, 4, 3, 3, false), // more credits than reached pairs
        (3, 3, 3, 3, true),
        (3, 3, 4, 3, true), // an extra observation can be left uncredited
        (3, 3, 4, 4, false),
        (4, 4, 4, 4, true),
        (4, 4, 4, 2, false), // three positive minima cannot total two
    ] {
        let inputs = json!({
            "plan_recorded_before_run":true, "n_required_scenarios":3,
            "n_scenarios_with_positive_minimum":3, "n_scenarios_meeting_minimum":3,
            "n_credited_pairs":credited, "n_distinct_reached_pairs_in_run":reached,
            "n_distinct_credited_pairs_in_run":unique, "n_total_minimum":minimum
        });
        assert_eq!(
            predicate(&mut s, "ScenarioCoverageCheck", &inputs),
            expected,
            "{inputs}"
        );
    }
}

#[test]
fn guarantee_trials_need_current_evidence_from_both_sides() {
    let mut s = Sema::open(None).unwrap();
    let mut inputs = json!({
        "n_current_guarantee_version":2, "n_supplier_trial_guarantee_version":2,
        "n_consumer_trial_guarantee_version":2, "n_consumer_inputs_outside_guarantee":0,
        "supplier_delivered_as_promised":true, "consumer_completed_next_step":true,
        "limiting_case_defined":true, "consumer_exercised_limiting_case":true
    });
    let mut accepted = |evidence: &Value| predicate(&mut s, "GuaranteeTrial", evidence);
    assert!(accepted(&inputs));
    for (field, value) in [
        ("n_supplier_trial_guarantee_version", json!(1)),
        ("n_consumer_trial_guarantee_version", json!(1)),
        ("n_current_guarantee_version", json!(3)),
        ("n_consumer_inputs_outside_guarantee", json!(1)),
        ("supplier_delivered_as_promised", json!(false)),
        ("consumer_completed_next_step", json!(false)),
    ] {
        let mut changed = inputs.clone();
        changed[field] = value;
        assert!(!accepted(&changed), "accepted changed {field}");
    }
    inputs["consumer_exercised_limiting_case"] = json!(false);
    assert!(!accepted(&inputs));
    inputs["limiting_case_defined"] = json!(false);
    assert!(accepted(&inputs));
}

#[test]
fn a_reference_in_search_never_turns_into_a_different_edition() {
    let mut s = Sema::open(None).unwrap();
    let card = call(&mut s, "sema_lookup", json!({"ref":"Care"}));
    let pin = card["sema_id"].as_str().unwrap();
    let short = card["sema_ref"].as_str().unwrap();
    for (query, kind) in [(short, "short"), (pin, "full"), (pin, "full")] {
        let hits = call(&mut s, "sema_search", json!({"query":query}));
        assert_eq!(hits.as_array().unwrap().len(), 1);
        assert_eq!(hits[0]["sema_id"], pin);
        assert_eq!(hits[0]["reference_match"], kind);
    }
    let last = if pin.ends_with('0') { "1" } else { "0" };
    let wrong = format!("{}{last}", &pin[..pin.len() - 1]);
    let old = card["_meta"]["supersedes"][0].as_str().unwrap();
    for query in [
        wrong,
        old.to_string(),
        pin[..pin.len() - 1].to_string(),
        format!("Is {pin} still in force?"),
        format!("{old} {pin}"),
        format!("What is {short}?"),
    ] {
        rejects(&mut s, "sema_search", json!({"query":query}));
    }
    let hidden = json!({"query":pin,"layer":"Society"}).to_string();
    assert!(s
        .call("sema_search", &hidden)
        .unwrap_err()
        .contains("filters"));
    for query in [
        "C#",
        "C#/.NET",
        "issue #42",
        "issue#42",
        "#planning",
        "PR#12 is waiting",
    ] {
        assert!(call(&mut s, "sema_search", json!({"query":query})).is_array());
    }
}

#[test]
fn search_summaries_reset_and_resolution_respects_depth() {
    let mut s = Sema::open(None).unwrap();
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
fn a_replaced_id_is_explained_and_a_current_one_stays_current() {
    let mut s = Sema::open(None).unwrap();
    let vote = call(&mut s, "sema_lookup", json!({"ref":"Vote"}));
    let (current, old) = (&vote["sema_id"], &vote["_meta"]["supersedes"][0]);
    let halted = call(&mut s, "sema_handshake", json!({"ref":old,"mode":"strict"}));
    assert_eq!(halted["verdict"], "HALT");
    assert_eq!(halted["reason"], "Older version");
    assert_eq!(&halted["full_sema_id"], current);
    let refused = s.call("sema_lookup", &json!({"ref":old}).to_string());
    assert_eq!(refused.unwrap_err(), halted["action"]);

    // A local card can claim any history. It cannot make a current ID look old.
    let claim = json!({"handle":"Successor","mechanism":"Another word.",
        "_meta":{"path":["Mind","Memory"],"ring":0,"tier":0,"supersedes":[current,old]}});
    let minted = call(&mut s, "sema_mint", json!({"card":claim}))["sema_id"].clone();
    let same = json!({"ref":current,"mode":"strict","your_canonicalization":3});
    assert_eq!(call(&mut s, "sema_handshake", same)["verdict"], "PROCEED");
    let split = call(&mut s, "sema_handshake", json!({"ref":old}));
    assert_eq!(split["verdict"], "HALT");
    assert!(split.get("full_sema_id").is_none());
    for id in [current, &minted] {
        assert!(split["action"]
            .as_str()
            .unwrap()
            .contains(id.as_str().unwrap()));
    }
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
fn a_soft_link_cannot_duplicate_a_dependency_in_another_spelling() {
    let mut s = Sema::open(None).unwrap();
    let gate = call(&mut s, "sema_lookup", json!({"ref":"Gate"}));
    let mut card = json!({
        "handle":"OverlapProbe",
        "mechanism":"Consult {{gate}}.",
        "dependencies":{"references":{"gate":gate["sema_id"]}},
        "_meta":{"path":["Mind","Memory"],"ring":0,"tier":0,"related":["Task"]}
    });
    assert_eq!(
        call(&mut s, "sema_validate", json!({"card":card}))["valid"],
        true
    );
    for related in [
        json!("Gate"),
        json!("Gate#1234"),
        json!("sema:Gate"),
        gate["sema_id"].clone(),
    ] {
        card["_meta"]["related"] = json!([related]);
        rejects(&mut s, "sema_validate", json!({"card":card}));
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

#[test]
fn claims_tools_open_over_mcp_only_when_the_operator_asks() {
    let mut open = Sema::open(None).unwrap().with_claims_tools().unwrap();
    let mut plain = Sema::open(None).unwrap();
    let mut skills = Sema::agent_skills().unwrap();
    assert!(Sema::agent_skills().unwrap().with_claims_tools().is_err());
    for (server, offered) in [(&mut open, true), (&mut plain, false), (&mut skills, false)] {
        let mut result = |method: &str, params: Value| -> Value {
            let request = json!({"jsonrpc":"2.0", "id":1, "method":method, "params":params});
            let reply = server.rpc(&request.to_string()).unwrap();
            serde_json::from_str::<Value>(&reply).unwrap()["result"].take()
        };
        let list = result("tools/list", json!({}));
        for name in ["sema_claims", "sema_replay_claim"] {
            let tools = list["tools"].as_array().unwrap();
            assert_eq!(tools.iter().any(|tool| tool["name"] == name), offered);
        }
        // Hiding a tool is not enough. A client can call it by name.
        for (name, arguments) in [
            ("sema_claims", json!({"ref":"Think"})),
            ("sema_replay_claim", json!({})),
        ] {
            let reply = result("tools/call", json!({"name":name, "arguments":arguments}));
            let text = reply["content"][0]["text"].as_str().unwrap();
            assert_eq!(text.contains("--with-claims"), !offered, "{text}");
            assert_eq!(reply["isError"], !offered || name == "sema_replay_claim");
        }
        // The short names of the command line must not open a way around the switch.
        for name in ["claims", "replay_claim"] {
            let params = json!({"name":name, "arguments":{"ref":"Think"}});
            let request = json!({"jsonrpc":"2.0", "id":1, "method":"tools/call", "params":params});
            let reply = server.rpc(&request.to_string()).unwrap();
            assert!(reply.contains("Unknown tool"), "{reply}");
        }
    }
}

#[test]
fn claims_mcp_replays_only_the_exact_bootstrap_link() {
    let mut app = Sema::open(None).unwrap();
    let mut skills = Sema::agent_skills().unwrap();
    let record = call(&mut app, "sema_claims", json!({"ref":"Think"}));
    let def = call(&mut app, "sema_lookup", json!({"ref":"Think"}));
    assert_eq!(def["sema_id"], record["definition"]);
    let link = &record["claims"]
        .as_array()
        .unwrap()
        .iter()
        .find(|r| r["name"] == "NoExternalWrites")
        .unwrap()["link"];
    let mut packet = json!({"claim":link["claim"],"definition":link["definition"],"binding":link["binding"],"inputs":{"n_external_writes":0}});
    let answer = call(&mut app, "sema_replay_claim", packet.clone());
    assert_eq!(answer["state"], "supported");
    assert_eq!(answer["action_authorized"], false);
    assert_eq!(answer["definition_verification"], "incomplete");
    rejects(&mut skills, "sema_claims", json!({"ref":"Think"}));
    rejects(&mut skills, "sema_replay_claim", packet.clone());
    packet["definition"] = json!("Think");
    rejects(&mut app, "sema_replay_claim", packet.clone());
    packet["definition"] = def["sema_id"].clone();
    packet["binding"] = json!("old");
    rejects(&mut app, "sema_replay_claim", packet);
}
