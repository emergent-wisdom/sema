//! Two correct answers can legitimately disagree about different questions.
use sema_claims::Library;
use serde_json::{json, Value};

fn replay(library: &Library, word: &str, question: &str, inputs: Value) -> Value {
    let choices = library.for_word(word).unwrap();
    let link = &choices["claims"]
        .as_array()
        .unwrap()
        .iter()
        .find(|row| row["name"] == question)
        .unwrap()["link"];
    let message = json!({
        "definition": link["definition"],
        "claim": link["claim"],
        "binding": link["binding"],
        "inputs": inputs,
    });
    let outcome = library.check(&message.to_string(), true).unwrap();
    assert_eq!(outcome["binding_checked"], true);
    assert_eq!(outcome["action_authorized"], false);
    assert_eq!(outcome["definition_verification"], "incomplete");
    outcome["state"].clone()
}

#[test]
fn a_large_filter_can_exceed_one_profiles_domain() {
    let lib = Library::bundled().unwrap();
    let bounded = json!({
        "n_outside_input":0,"n_false_in_output":0,
        "n_first_result_set":9,"n_replay_result_set":9,
        "n_output_size":10001,"n_limit":10001
    });
    let count = json!({"matches":10002,"limit":10001,"returned":10001});
    assert_eq!(
        replay(&lib, "Select", "SelectProfile", bounded),
        "contradicted"
    );
    assert_eq!(
        replay(&lib, "Select", "SelectionCountWithLimit", count),
        "supported"
    );
    let incomplete = json!({"limit":10001,"returned":10001});
    assert_eq!(
        replay(&lib, "Select", "SelectionCountWithLimit", incomplete),
        "unresolved"
    );
}

#[test]
fn passing_a_subset_check_can_hide_a_missing_match() {
    let lib = Library::bundled().unwrap();
    let bounded = json!({
        "n_outside_input":0,"n_false_in_output":0,
        "n_first_result_set":9,"n_replay_result_set":9,
        "n_output_size":2,"n_limit":5
    });
    assert_eq!(
        replay(&lib, "Select", "SelectProfile", bounded),
        "supported"
    );
    let count = json!({"matches":3,"limit":5,"returned":2});
    assert_eq!(
        replay(&lib, "Select", "SelectionCountWithLimit", count),
        "contradicted"
    );
}

#[test]
fn correct_accounting_does_not_authorize_an_overdraft() {
    let lib = Library::bundled().unwrap();
    let signed = json!({
        "credit_before":4,"debt_before":0,"inflow":2,
        "outflow":9,"credit_after":0,"debt_after":3
    });
    let request = json!({"available":6,"requested":9,"reserve":0});
    assert_eq!(
        replay(&lib, "Budget", "NetBalanceWithOverdraft", signed),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Budget", "DebitAdmissible", request),
        "contradicted"
    );
}

#[test]
fn complete_inspection_can_find_a_failure() {
    let lib = Library::bundled().unwrap();
    let ran = json!({"declared":4,"distinct_passed":3,"distinct_failed":1,"both":0,"outside":0});
    let passed = json!({"required":4,"passed_required":3,"failed_required":1,"unknown_required":0});
    for word in ["Spec", "Goal"] {
        assert_eq!(
            replay(&lib, word, "AllDeclaredTestsRun", ran.clone()),
            "supported"
        );
        assert_eq!(
            replay(&lib, word, "AllDeclaredTestsPassed", passed.clone()),
            "contradicted"
        );
    }
}

#[test]
fn participation_and_approval_are_independent() {
    let lib = Library::bundled().unwrap();
    // Exactly three participants, two of whom opposed the proposal.
    let votes = json!({"eligible":5,"required":3,"yes_count":1,"no_count":2,"both_sets":0});
    assert_eq!(
        replay(&lib, "Quorum", "DistinctTurnoutReached", votes.clone()),
        "supported"
    );
    let majority = json!({"eligible":5,"yes_count":1,"no_count":2});
    assert_eq!(
        replay(&lib, "Vote", "StrictBinaryMajority", majority),
        "contradicted"
    );
    let more_yes = json!({"eligible":5,"required":3,"yes_count":2,"no_count":0,"both_sets":0});
    assert_eq!(
        replay(&lib, "Vote", "DistinctTurnoutReached", more_yes),
        "contradicted"
    );
    let too_few = json!({"eligible":5,"yes_count":2,"no_count":0});
    assert_eq!(
        replay(&lib, "Vote", "StrictBinaryMajority", too_few),
        "supported"
    );
    let mut double = votes;
    double["both_sets"] = json!(1);
    assert_eq!(
        replay(&lib, "Quorum", "DistinctTurnoutReached", double),
        "contradicted"
    );
}

#[test]
fn a_penalty_can_still_bind_after_it_stops_deterring() {
    let lib = Library::bundled().unwrap();
    let contract = json!({
        "enforcement_available":true,"unilateral_exit":false,
        "terms_sequence":4,"choice_sequence":5
    });
    let valuation = json!({"penalty":5,"benefit":7,"penalty_unit":8,"benefit_unit":8});
    assert_eq!(
        replay(&lib, "CommitmentDevice", "CommitmentStillBinding", contract),
        "supported"
    );
    assert_eq!(
        replay(
            &lib,
            "CommitmentDevice",
            "PenaltyOutweighsTemptation",
            valuation
        ),
        "contradicted"
    );
}

#[test]
fn a_correct_audit_can_report_an_unsuccessful_write() {
    let lib = Library::bundled().unwrap();
    let audit = json!({
        "n_audit_time":10,"n_write_time":9,"n_observed":6,
        "n_expected":5,"reported_match":false
    });
    let state = json!({
        "write_target":1,"read_target":1,"write_sequence":1,
        "read_sequence":2,"expected_state":5,"observed_state":6
    });
    assert_eq!(
        replay(&lib, "StateAudit", "StateAuditProfile", audit),
        "supported"
    );
    assert_eq!(
        replay(&lib, "StateAudit", "ReadbackMatchesWrite", state),
        "contradicted"
    );
}

#[test]
fn the_same_snippet_in_a_different_build_or_spec_does_not_match() {
    let lib = Library::bundled().unwrap();
    let mut trace = json!({
        "signed_artifact":8, "evaluated_artifact":8,
        "signed_spec":2, "applied_spec":2,
        "signed_clause":12, "disputed_clause":12
    });
    let question = "TraceTargetsThisEvaluation";
    for word in ["FailureTrace", "ReceptivityGate"] {
        assert_eq!(replay(&lib, word, question, trace.clone()), "supported");
        for key in ["evaluated_artifact", "applied_spec", "disputed_clause"] {
            let original = trace[key].take();
            trace[key] = json!(999);
            assert_eq!(replay(&lib, word, question, trace.clone()), "contradicted");
            trace[key] = original;
        }
    }
}

#[test]
fn matching_a_replay_cannot_decide_a_statistical_tie() {
    let lib = Library::bundled().unwrap();
    // In [4, 8, 8, 4], both values appear twice. Repeating the choice
    // of 8 is deterministic but violates the declared first-seen rule.
    let replayed = json!({"n_inputs":4,"n_scalar_outputs":1,"n_first_value":8,"n_replay_value":8});
    assert_eq!(
        replay(&lib, "Aggregate", "AggregateProfile", replayed),
        "supported"
    );
    let mut candidate = json!({
        "sample_length":4,"candidate_count":2,"maximum_count":2,
        "candidate_index":1,"first_maximum_index":0
    });
    let question = "ModalWinnerByFirstOccurrence";
    assert_eq!(
        replay(&lib, "Aggregate", question, candidate.clone()),
        "contradicted"
    );
    candidate["candidate_index"] = json!(0);
    assert_eq!(replay(&lib, "Aggregate", question, candidate), "supported");
}
