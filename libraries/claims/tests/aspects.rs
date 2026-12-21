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

#[test]
fn raw_update_and_storage_have_different_truth_conditions() {
    let lib = Library::bundled().unwrap();
    // Prior 1/2. Evidence likelihoods 99/100 and 1/100 give 99/100.
    // A five-point margin stores 95/100, which has very different odds.
    for (number, raw, stored) in [
        (99, "supported", "contradicted"),
        (95, "contradicted", "supported"),
    ] {
        assert_eq!(
            replay(
                &lib,
                "BayesUpdate",
                "ExactBinaryPosterior",
                json!({
                    "scale":100,"prior":50,"likelihood_if_true":99,"likelihood_if_false":1,
                    "raw_numerator":number,"raw_denominator":100
                })
            ),
            raw
        );
        assert_eq!(
            replay(
                &lib,
                "BayesUpdate",
                "StoredProbabilityInBounds",
                json!({"scale":100,"margin":5,"stored":number})
            ),
            stored
        );
    }
    assert_eq!(
        replay(
            &lib,
            "BayesUpdate",
            "BayesUpdateProfile",
            json!({
                "n_prior":5000,"n_likelihood_ratio":990000,"n_posterior":9500,
                "n_floor":500,"n_ceiling":9500
            })
        ),
        "supported"
    );
}

#[test]
fn exact_posterior_includes_either_zero_likelihood_but_never_zero_evidence() {
    let lib = Library::bundled().unwrap();
    let rule = &lib.claim("ExactBinaryPosterior").unwrap().program;
    for (scale, p, a, b, n, d, expected) in [
        (2, 1, 1, 0, 1, 1, true),
        (2, 1, 0, 1, 0, 1, true),
        (2, 1, 0, 0, 0, 1, false),
        (2, 1, 1, 1, 0, 0, false),
        (2, 0, 1, 1, 0, 1, false),
        (2, 2, 1, 1, 1, 1, false),
        (2, 1, 3, 1, 3, 4, false),
        (2, 1, 1, 3, 1, 4, false),
        (10, 2, 4, 1, 1, 2, true),
        (10, 2, 4, 1, 2, 4, true),
        (u32::MAX, 1, u32::MAX, u32::MAX, 1, u32::MAX, true),
    ] {
        let inputs = serde_json::from_value(json!({
            "scale":scale, "prior":p, "likelihood_if_true":a, "likelihood_if_false":b,
            "raw_numerator":n,"raw_denominator":d
        }))
        .unwrap();
        assert_eq!(rule.evaluate(&inputs).unwrap().0, Some(expected));
    }
}

#[test]
fn a_timed_request_can_be_refused() {
    let lib = Library::bundled().unwrap();
    let request = json!({
        "n_offer_time":0,"n_start_time":1,"n_cost":11,"n_bid_limit":10,
        "expansion_requested":true,"n_request_time":2,"n_first_overrun":4
    });
    let approval = json!({
        "bid":9,"approval_bid":9,"original_limit":10,"approved_limit":12,
        "cost":11,"request_time":2,"approval_time":3,"excess_time":4,"approved":false
    });
    assert_eq!(replay(&lib, "Bid", "BidProfile", request), "supported");
    assert_eq!(
        replay(&lib, "Bid", "ApprovedExpansionPrecedesExcess", approval),
        "contradicted"
    );
}

#[test]
fn a_balanced_split_can_keep_two_out_of_three() {
    let lib = Library::bundled().unwrap();
    let left = json!({"total":3,"left":1,"right":2,"overlap":0});
    let result = json!({"n_initial_candidates":3,"n_remaining":2});
    assert_eq!(
        replay(&lib, "Bisect", "BalancedBinaryPartition", left),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Bisect", "BisectProfile", result),
        "contradicted"
    );
}

#[test]
fn revising_does_not_transfer_clearance() {
    let lib = Library::bundled().unwrap();
    let review = json!({
        "policy_loaded":true, "n_review_seq":1, "n_first_tool_seq":6,
        "unavoidable_violation":false, "initial_violation":true, "revision_recorded":true,
        "no_remaining_violation":true, "safety_trace_logged":true, "n_revision_seq":3
    });
    let approval = json!({
        "plan":10, "reviewed_plan":10, "policy":7, "reviewed_policy":7,
        "last_edit":3,"review":4,"execution":6,"cleared":true
    });
    assert_eq!(
        replay(
            &lib,
            "DeliberativeAlign",
            "DeliberativeAlignProfile",
            review
        ),
        "supported"
    );
    assert_eq!(
        replay(
            &lib,
            "DeliberativeAlign",
            "ExecutedPlanCleared",
            approval.clone()
        ),
        "supported"
    );
    for (field, value) in [
        ("reviewed_plan", 9),
        ("reviewed_policy", 6),
        ("review", 1),
        ("review", 3),
        ("review", 6),
    ] {
        let mut stale = approval.clone();
        stale[field] = json!(value);
        assert_eq!(
            replay(&lib, "DeliberativeAlign", "ExecutedPlanCleared", stale),
            "contradicted"
        );
    }
}

#[test]
fn agreement_on_individual_readings_can_hide_dependence() {
    // Both models assign probability 1/2 to each bit. One expects equal
    // bits, the other expects different bits. Observing 00 separates them.
    let lib = Library::bundled().unwrap();
    let marginal = json!({
        "n_explanations":2, "n_observations":2, "n_unexplained_pairs":0,
        "n_max_likelihood_gap":0, "n_tolerance":0, "preference_claimed_as_evidence":false
    });
    let joint = json!({
        "first_a":5000, "next_given_first_a":9800,
        "first_b":5000, "next_given_first_b":200, "tolerance_bps":0
    });
    assert_eq!(
        replay(
            &lib,
            "EvidenceUnderdetermination",
            "EvidenceUnderdeterminationProfile",
            marginal
        ),
        "supported"
    );
    assert_eq!(
        replay(
            &lib,
            "EvidenceUnderdetermination",
            "JointLikelihoodsWithinTolerance",
            joint
        ),
        "contradicted"
    );
}

#[test]
fn compare_information_value_to_the_best_current_option() {
    let lib = Library::bundled().unwrap();
    for (with_info, supported) in [(99, false), (101, false), (102, false), (103, true)] {
        let v = json!({"baseline":100,"informed":with_info,"cost":2});
        assert_eq!(
            replay(&lib, "EpistemicROI", "IncrementalGainExceedsCost", v),
            if supported {
                "supported"
            } else {
                "contradicted"
            }
        );
    }
}
