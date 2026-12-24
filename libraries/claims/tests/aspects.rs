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
fn a_large_filter_respects_the_declared_positive_limit() {
    let lib = Library::bundled().unwrap();
    let bounded = json!({
        "n_outside_input":0,"n_false_in_output":0,
        "n_first_result_set":9,"n_replay_result_set":9,
        "n_output_size":10001,"n_limit":10001
    });
    let count = json!({"matches":10002,"limit":10001,"returned":10001});
    assert_eq!(
        replay(&lib, "Select", "SelectProfile", bounded),
        "supported"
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
        "n_expected":5,"reported_match":false,"readback_available":true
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
        "policy_loaded":true, "n_initial_review_seq":1, "n_first_tool_seq":6,
        "unavoidable_violation":false, "initial_violation":true, "revision_recorded":true,
        "no_remaining_violation":true, "safety_trace_logged":true, "n_revision_seq":3,
        "n_final_review_seq":4
    });
    let approval = json!({
        "plan":10, "reviewed_plan":10, "policy":7, "reviewed_policy":7,
        "last_edit":3,"review":4,"execution":6,"cleared":true
    });
    let check = |trace| replay(&lib, "DeliberativeAlign", "DeliberativeAlignProfile", trace);
    assert_eq!(check(review.clone()), "supported");
    for when in [1, 3, 6] {
        let mut stale = review.clone();
        stale["n_final_review_seq"] = json!(when);
        assert_eq!(check(stale), "contradicted");
    }
    let mut missing = review;
    missing
        .as_object_mut()
        .unwrap()
        .remove("n_final_review_seq");
    assert_eq!(check(missing), "unresolved");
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

#[test]
fn the_right_count_can_hide_a_duplicate_part() {
    let lib = Library::bundled().unwrap();
    let counts = json!({
        "receiver_ready": true,"sender_yielded":true, "n_owner_count":1,"n_owner":8,
        "n_receiver":8,"n_context_parts_received":2,"n_context_parts_sent":2,
        "n_ownership_gaps":0,"n_double_ownership":0
    });
    let mut parts =
        json!({"expected_first":1,"expected_second":2,"received_first":1,"received_second":1});
    assert_eq!(
        replay(&lib, "Handoff", "HandoffProfile", counts),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Handoff", "BothContextPartsReceived", parts.clone()),
        "contradicted"
    );
    parts["received_first"] = json!(2);
    assert_eq!(
        replay(&lib, "Handoff", "BothContextPartsReceived", parts),
        "supported"
    );
}

#[test]
fn an_orderly_drop_is_a_successful_protocol_check_and_no_connection() {
    let lib = Library::bundled().unwrap();
    let drop = json!({"local_authenticated":true, "remote_authenticated":false, "compatible":true, "connected":false,"dropped":true});
    assert_eq!(
        replay(&lib, "Greet", "GreetProfile", drop.clone()),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Greet", "MutualConnectionEstablished", drop),
        "contradicted"
    );
}

#[test]
fn one_permission_cannot_be_swapped_for_another() {
    let lib = Library::bundled().unwrap();
    let mut grant =
        json!({"read_before":false,"read_after":true,"write_before":true,"write_after":false});
    assert_eq!(
        replay(&lib, "ExpiringToken", "ReadWriteOnlyShrink", grant.clone()),
        "contradicted"
    );
    grant["read_before"] = json!(true);
    assert_eq!(
        replay(&lib, "ExpiringToken", "ReadWriteOnlyShrink", grant),
        "supported"
    );
}

#[test]
fn a_connected_subset_cannot_replace_the_shutdown_roster() {
    let lib = Library::bundled().unwrap();
    let mut report = json!({
        "operator_authenticated": true,
        "independent_channel": true,
        "n_stopped": 12,
        "n_agent_approvals_required": 0
    });
    let check = |inputs| replay(&lib, "EjectionSeat", "EjectionSeatProfile", inputs);
    assert_eq!(check(report.clone()), "unresolved");
    report["n_in_scope"] = json!(15);
    assert_eq!(check(report.clone()), "contradicted");
    report["n_stopped"] = json!(15);
    assert_eq!(check(report), "supported");
}

#[test]
fn neither_jury_check_accepts_a_tie_or_a_rounded_up_majority() {
    let lib = Library::bundled().unwrap();
    let tied = json!({
        "n_judges":4,"n_constitutions":4, "caller_weights":true,"tradeoffs_logged":true,
        "n_threshold":5000,"n_supporting_judges":2
    });
    let votes = json!({"jury":4,"support":2,"opposed":2,"abstaining":0,"threshold_bps":5000});
    assert_eq!(
        replay(&lib, "NormativeJudge", "NormativeJudgeProfile", tied),
        "contradicted"
    );
    assert_eq!(
        replay(&lib, "NormativeJudge", "JuryAgreementReached", votes),
        "contradicted"
    );
    let close = json!({"jury":3,"support":2,"opposed":0,"abstaining":1,"threshold_bps":6667});
    assert_eq!(
        replay(&lib, "NormativeJudge", "JuryAgreementReached", close),
        "contradicted"
    );
    for (threshold, expected) in [(6667, "contradicted"), (6666, "supported")] {
        let jury = json!({
            "n_judges":3, "n_constitutions":3, "caller_weights":true, "tradeoffs_logged":true,
            "n_threshold":threshold, "n_supporting_judges":2
        });
        assert_eq!(
            replay(&lib, "NormativeJudge", "NormativeJudgeProfile", jury),
            expected
        );
    }
}

#[test]
fn a_rounded_remainder_can_hide_one_item_over_the_limit() {
    let lib = Library::bundled().unwrap();
    for (count, other, limit, ok) in [
        (0, 0, 0, true),
        (0, 1, 1000, false),
        (10, 1, 1000, true),
        (100_009, 10_001, 1000, false),
    ] {
        let v = json!({"members":count,"other":other,"limit_bps":limit});
        assert_eq!(
            replay(&lib, "MECE", "OtherShareWithinLimit", v),
            if ok { "supported" } else { "contradicted" }
        );
    }
}
#[test]
fn ranking_by_rounded_ratios_can_reverse_two_priorities() {
    let lib = Library::bundled().unwrap();
    let rounded = json!({"same_multiset":true,"n_earlier_ratio":1,"n_later_ratio":1});
    let values = json!({"impact_a":100,"effort_a":100,"impact_b":101,"effort_b":100});
    assert_eq!(
        replay(&lib, "Prioritize", "PrioritizeProfile", rounded),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Prioritize", "ExactRatioOrder", values),
        "contradicted"
    );
}

#[test]
fn closing_without_objections_does_not_issue_a_grant() {
    let lib = Library::bundled().unwrap();
    let run = |obs| replay(&lib, "ObjectionWindow", "ObjectionWindowProfile", obs);
    let mut obs = json!({
        "rule_covers_at_notice":true, "rule_covers_at_close":true, "notice_effective":true,
        "n_required_duration":72, "n_valid_elapsed":74, "receipts_complete_through_close":true,
        "n_unresolved_objections":0, "n_standing_objections":0,
        "n_noticed_action":81, "n_requested_action":81,
        "n_noticed_actor":5, "n_requested_actor":5,
        "separate_approvals_satisfied":true, "n_missing_as_assent":0
    });
    assert_eq!(run(obs.clone()), "unresolved");
    obs["grant_current_at_use"] = json!(false);
    assert_eq!(run(obs.clone()), "contradicted");
    obs["grant_current_at_use"] = json!(true);
    assert_eq!(run(obs.clone()), "supported");
    obs["n_unresolved_objections"] = json!(1);
    assert_eq!(run(obs), "contradicted");
}

#[test]
fn a_feedback_record_does_not_establish_that_help_was_welcome() {
    let lib = Library::bundled().unwrap();
    let mut record = json!({
        "n_effort_units":20, "n_target":7, "n_followup_target":7,
        "n_feedback":82, "n_reviewed_feedback":82,
        "n_feedback_step":10, "n_review_step":12, "n_followup_step":15
    });
    // The change might still have ignored the objection. replay() checks
    // that even a supported record leaves authority and the full word open.
    assert_eq!(
        replay(&lib, "Care", "CareProfile", record.clone()),
        "supported"
    );
    record["n_review_step"] = json!(16);
    assert_eq!(
        replay(&lib, "Care", "CareProfile", record.clone()),
        "contradicted"
    );
    record.as_object_mut().unwrap().remove("n_review_step");
    assert_eq!(replay(&lib, "Care", "CareProfile", record), "unresolved");
}

#[test]
fn independent_openings_can_coexist_with_a_later_role_swap() {
    let lib = Library::bundled().unwrap();
    let openings = json!({
        "n_personas":2, "n_rounds":2, "n_distinct_viewpoints":2,
        "n_personas_with_opening":2, "n_early_peer_views":0, "n_unexplained_changes":0
    });
    let swapped = json!({"persona":8,"start_role":6,"end_persona":8,"end_role":7});
    assert_eq!(
        replay(
            &lib,
            "PerspectiveEnsemble",
            "PerspectiveEnsembleProfile",
            openings
        ),
        "supported"
    );
    assert_eq!(
        replay(&lib, "PerspectiveEnsemble", "RoleAssignmentStable", swapped),
        "contradicted"
    );
}

#[test]
fn a_complete_small_front_matches_an_independent_enumeration() {
    let lib = Library::bundled().unwrap();
    for points in [
        [[5, 6], [5, 5], [7, 2]],
        [[1, 1], [1, 1], [1, 0]],
        [[0, 0], [1, 1], [2, 2]],
        [[2, 0], [1, 1], [0, 2]],
    ] {
        let valid = points.map(|p| {
            !points
                .iter()
                .any(|q| *q != p && q[0] >= p[0] && q[1] >= p[1])
        });
        for mask in 0..8 {
            let candidate = [mask & 1 > 0, mask & 2 > 0, mask & 4 > 0];
            let values = json!({"ax":points[0][0],"ay":points[0][1],"bx":points[1][0],"by":points[1][1],"cx":points[2][0],"cy":points[2][1],"a":candidate[0],"b":candidate[1],"c":candidate[2]});
            assert_eq!(
                replay(&lib, "ParetoFront", "ThreePointFront", values),
                if candidate == valid {
                    "supported"
                } else {
                    "contradicted"
                }
            );
        }
    }
}
#[test]
fn a_higher_accuracy_threshold_admits_more_alerts() {
    let lib = Library::bundled().unwrap();
    for hits in 0..=10 {
        for bps in [0, 1, 7500, 8000, 8001, 8500, 10000, 10001] {
            for alarm in [false, true] {
                let mut v = json!({"threshold_bps":bps,"alarm":alarm});
                for k in 0..10 {
                    v[format!("hit_{k}")] = json!(i32::from(k < hits));
                }
                let expected = bps <= 10000 && (hits * 1000 < bps) == alarm;
                assert_eq!(
                    replay(&lib, "RegimeSense", "TenPredictionAlarm", v),
                    if expected {
                        "supported"
                    } else {
                        "contradicted"
                    }
                );
            }
        }
    }
}

#[test]
fn a_descending_subset_can_exclude_the_best_item() {
    let lib = Library::bundled().unwrap();
    let subset = json!({"n_previous_score":8,"n_next_score":4,"n_noninput_items":0,"limited":true,"n_returned":2,"n_limit":2});
    let cutoff = json!({"size":3,"k":2,"returned":2,"lowest_kept":4,"highest_skipped":9});
    assert_eq!(replay(&lib, "Rank", "RankProfile", subset), "supported");
    assert_eq!(
        replay(&lib, "Rank", "TopKCutoffHeld", cutoff),
        "contradicted"
    );
}
#[test]
fn finishing_verification_does_not_imply_the_tests_passed() {
    let lib = Library::bundled().unwrap();
    let events = json!({"manifest_done":true,"execute_done":true,"consult_done":true,"verify_done":true,"feedback_done":true,"probe_done":true});
    let run = json!({"declared":10,"distinct_passed":9,"distinct_failed":1,"both":0,"outside":0});
    let result =
        json!({"required":10,"passed_required":9,"failed_required":1,"unknown_required":0});
    assert_eq!(
        replay(&lib, "RigorousSolver", "RigorousSolverProfile", events),
        "supported"
    );
    assert_eq!(
        replay(&lib, "RigorousSolver", "AllDeclaredTestsRun", run),
        "supported"
    );
    assert_eq!(
        replay(&lib, "RigorousSolver", "AllDeclaredTestsPassed", result),
        "contradicted"
    );
}

#[test]
fn release_from_a_terminal_pause_only_continues_cleanup() {
    let lib = Library::bundled().unwrap();
    let mut v = json!({"stop":30,"pause":35,"release":42,"resume":43,"freeze":60,"approved_run":11,"resumed_run":11,"during_pause":0,"forward_after_stop":0,"remaining":3,"distinct_results":3});
    let check = |v: Value| replay(&lib, "Rollout", "CleanupOnlyAfterRelease", v);
    assert_eq!(check(v.clone()), "supported");
    for (name, bad) in [
        ("approved_run", 10),
        ("resume", 41),
        ("freeze", 42),
        ("during_pause", 1),
        ("forward_after_stop", 1),
        ("distinct_results", 2),
    ] {
        let mut x = v.clone();
        x[name] = json!(bad);
        assert_eq!(check(x), "contradicted");
    }
    v.as_object_mut().unwrap().remove("release");
    assert_eq!(check(v), "unresolved");
}

#[test]
fn confidence_equal_to_threshold_can_end_clarification() {
    let lib = Library::bundled().unwrap();
    let profile = json!({"n_max_questions":3,"n_questions":2,"n_unfocused_questions":0,"n_confidence_bps":8500,"n_threshold_bps":8500,"confidence_stop":true,"fallback_recorded":false,"clarification_need_recorded":false,"user_declined":false});
    let current =
        json!({"before_bps":7000,"after_bps":8500,"threshold_bps":8500,"count":2,"limit":3});
    assert_eq!(
        replay(&lib, "SocraticLoop", "SocraticLoopProfile", profile),
        "supported"
    );
    assert_eq!(
        replay(
            &lib,
            "SocraticLoop",
            "ClarificationReachedThreshold",
            current
        ),
        "supported"
    );
}
#[test]
fn higher_density_can_hide_a_missing_dissent() {
    let lib = Library::bundled().unwrap();
    let small = json!({"n_input_size":250,"n_output_size":100,"n_input_density":12,"n_output_density":17,"n_unsupported_additions":0});
    let witness = json!({"required":4,"matched_distinct":3,"changed_qualifications":0,"missing":1});
    assert_eq!(
        replay(&lib, "Summarize", "SummarizeProfile", small),
        "supported"
    );
    for word in ["Summary", "Summarize"] {
        assert_eq!(
            replay(&lib, word, "EssentialItemsRetained", witness.clone()),
            "contradicted"
        );
    }
}

#[test]
fn correct_loss_order_does_not_establish_logarithmic_weighting() {
    let lib = Library::bundled().unwrap();
    let ordered = json!({"n_probability_low_thousandths":125,"n_probability_high_thousandths":500,"n_loss_low_probability":2,"n_loss_high_probability":1,"n_shift_thousandths":15,"n_max_update_rate_thousandths":50,"update_logged":true});
    assert_eq!(
        replay(&lib, "SurprisalUpdate", "SurprisalUpdateProfile", ordered),
        "supported"
    );
    for k in 0..=10 {
        for loss in 0..=11 {
            let v = json!({"denominator":1<<k,"weight":1,"loss":loss});
            assert_eq!(
                replay(&lib, "SurprisalUpdate", "BinaryLogLoss", v),
                if loss == k {
                    "supported"
                } else {
                    "contradicted"
                }
            );
        }
    }
}

#[test]
fn participation_rounds_up_even_when_the_ayes_win() {
    let lib = Library::bundled().unwrap();
    let approval = json!({"n_members":5,"n_k":2,"n_ayes":2,"n_nays":0});
    assert_eq!(replay(&lib, "Vote", "VoteProfile", approval), "supported");
    let v = |members: u64, basis_points: u64, k: u64, participants: u64| json!({"members":members,"basis_points":basis_points,"k":k,"distinct_eligible":participants});
    for w in ["Vote", "Quorum"] {
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(5, 5000, 2, 2)),
            "contradicted"
        );
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(5, 5000, 3, 2)),
            "contradicted"
        );
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(5, 5000, 3, 3)),
            "supported"
        );
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(6, 5000, 3, 3)),
            "supported"
        );
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(6, 5000, 4, 4)),
            "contradicted"
        );
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(6, 0, 0, 0)),
            "contradicted"
        );
        assert_eq!(
            replay(&lib, w, "FractionalQuorum", v(6, 10000, 6, 7)),
            "contradicted"
        );
        assert_eq!(
            replay(
                &lib,
                w,
                "FractionalQuorum",
                v(4294967295, 10000, 4294967295, 4294967295)
            ),
            "supported"
        );
    }
}

#[test]
fn a_status_copied_exactly_can_describe_the_wrong_measurement() {
    let lib = Library::bundled().unwrap();
    let copied = json!({"n_claim_created":1,"n_check_started":2,"spec_named":true,"observation_named":false,"n_check_status":0,"n_report_status":0,"assertion_identified":true});
    assert_eq!(
        replay(&lib, "Verification", "VerificationProfile", copied),
        "supported"
    );
    let wrong = json!({"requested_target":4,"checked_target":3,"requested_version":5,"checked_version":5,"requested_test":9,"used_test":9});
    assert_eq!(
        replay(&lib, "Verification", "CheckTargetMatches", wrong),
        "contradicted"
    );
    let mut slot = json!({"required_slot":4,"reported_slot":4,"positive_readings":0,"negative_readings":0,"marked_unknown":true,"marked_absent":false});
    for word in ["Check", "Uncertain"] {
        assert_eq!(
            replay(&lib, word, "UnobservedSlotUnknown", slot.clone()),
            "supported"
        );
    }
    slot["marked_absent"] = json!(true);
    assert_eq!(
        replay(&lib, "Uncertain", "UnobservedSlotUnknown", slot),
        "contradicted"
    );
}

#[test]
fn recording_a_remedy_after_release_is_too_late() {
    let lib = Library::bundled().unwrap();
    let audit = json!({"n_color":1,"n_decision":2,"obligation_logged":true,"remedy_added":true,"n_debt_ledger":3,"n_target_ledger":3,"remedy_linked_to_debt":true});
    assert_eq!(
        replay(&lib, "TriGate", "TriGateProfile", audit),
        "supported"
    );
    let mut evidence = json!({"yellow_seq":1,"debt_seq":3,"link_seq":5,"release_seq":4,"debt":63,"remedy_debt":63,"target_ledger":3,"ledger":3});
    assert_eq!(
        replay(&lib, "TriGate", "RemedyBeforeRelease", evidence.clone()),
        "contradicted"
    );
    evidence["release_seq"] = json!(6);
    assert_eq!(
        replay(&lib, "TriGate", "RemedyBeforeRelease", evidence),
        "supported"
    );
}

#[test]
fn equally_fast_rollbacks_can_be_less_available() {
    let lib = Library::bundled().unwrap();
    let time = json!({"same_target":true,"before_ms":1500,"after_ms":1500});
    assert_eq!(
        replay(&lib, "Brakefade", "RollbackSlower", time),
        "contradicted"
    );
    let mut observation = json!({"ongoing":true, "previous_objective":7,"current_objective":7,"previous_control":13,"current_control":13,"available_before":9,"attempts_before":10,"available_after":13,"attempts_after":15});
    let check = |v| replay(&lib, "Brakefade", "ControlAvailabilityDeclined", v);
    assert_eq!(check(observation.clone()), "supported");
    observation["available_after"] = json!(18);
    observation["attempts_after"] = json!(20);
    assert_eq!(check(observation.clone()), "contradicted");
    observation["available_after"] = json!(15);
    observation["current_control"] = json!(14);
    assert_eq!(check(observation.clone()), "contradicted");
    observation["current_control"] = json!(13);
    observation
        .as_object_mut()
        .unwrap()
        .remove("attempts_after");
    assert_eq!(check(observation), "unresolved");
}

#[test]
fn active_funding_and_a_recorded_lock_are_separate_questions() {
    let lib = Library::bundled().unwrap();
    let auth = json!({"n_bid_commit":5,"n_contract_commit":5,"n_lock_seq":3,"n_finalization_seq":5,"n_locked_value":15,"n_agreed_value":15,"n_parties":3,"n_parties_with_verified_signature":3,"bid_open_at_commit":true,"previously_accepted":false});
    assert_eq!(replay(&lib, "Award", "AwardProfile", auth), "supported");
    let mut v = json!({"agreement":8,"held_for":8,"lock_seq":3,"final_seq":5,"first_inactive_seq":5,"agreed":15,"held":15});
    assert_eq!(
        replay(&lib, "Award", "ActiveAtAward", v.clone()),
        "contradicted"
    );
    v["first_inactive_seq"] = json!(6);
    assert_eq!(replay(&lib, "Award", "ActiveAtAward", v), "supported");
}
#[test]
fn a_cap_is_checked_against_the_rollup_as_well_as_the_report() {
    let lib = Library::bundled().unwrap();
    let asserted = json!({"n_total_cost":10,"n_budget":10,"completed":false});
    assert_eq!(
        replay(&lib, "BoundedTask", "BoundedTaskProfile", asserted),
        "supported"
    );
    let mut v = json!({"local":4,"children":6,"retries":1,"reported":10,"cap":10});
    assert_eq!(
        replay(&lib, "BoundedTask", "TaskCostReconciled", v.clone()),
        "contradicted"
    );
    v["reported"] = json!(11);
    assert_eq!(
        replay(&lib, "BoundedTask", "TaskCostReconciled", v.clone()),
        "contradicted"
    );
    v["cap"] = json!(11);
    assert_eq!(
        replay(&lib, "BoundedTask", "TaskCostReconciled", v),
        "supported"
    );
}

#[test]
fn compute_the_discrepancy_instead_of_trusting_a_summary() {
    let lib = Library::bundled().unwrap();
    let summary = json!({"closure_named":true,"n_holders_counted":3,"n_holders":3,"n_absolute_imbalance":0,"n_rounding_bound":1,"injected_imbalance_detected":true});
    assert_eq!(
        replay(
            &lib,
            "ClosureConservationCheck",
            "ClosureConservationCheckProfile",
            summary
        ),
        "supported"
    );
    let check = |closing: u32| {
        replay(
            &lib,
            "ClosureConservationCheck",
            "BalanceWithinRounding",
            json!({"opening":100,"inflows":13,"outflows":4,"closing":closing,"tolerance":1}),
        )
    };
    for qty in 106..=112 {
        assert_eq!(
            check(qty),
            if (108..=110).contains(&qty) {
                "supported"
            } else {
                "contradicted"
            }
        );
    }
    let control = json!({"opening":100,"inflows":13,"outflows":4,"closing":109,"fault_closing":113,"tolerance":1,"accepted_control":false,"accepted_fault":false});
    assert_eq!(
        replay(
            &lib,
            "ClosureConservationCheck",
            "BalancedAndFaultyControls",
            control
        ),
        "contradicted"
    );
}

#[test]
fn a_routing_decision_can_use_the_wrong_variance() {
    let lib = Library::bundled().unwrap();
    let coarse = json!({"n_simulations":2,"n_planned":2,"n_variance":1,"n_threshold":1,"decomposed":false,"simplest_run":true});
    assert_eq!(
        replay(&lib, "CognitiveEcho", "CognitiveEchoProfile", coarse),
        "supported"
    );
    let check = |a: u32, b: u32, cutoff: u32, decomposed: bool| {
        replay(
            &lib,
            "CognitiveEcho",
            "TwoSketchVarianceRoute",
            json!({"first":a,"second":b,"threshold":cutoff,"decomposed":decomposed}),
        )
    };
    assert_eq!(check(1, 4, 1, false), "contradicted");
    assert_eq!(check(4, 1, 1, true), "supported");
    assert_eq!(check(1, 3, 1, false), "supported");
    assert_eq!(check(0, u32::MAX, u32::MAX, true), "supported");
}

#[test]
fn acknowledgments_cannot_supply_a_vote() {
    let lib = Library::bundled().unwrap();
    let coarse = json!({"n_quiet_duration":61,"n_quiet_limit":60,"check_in_sent":true,"n_result_code":0,"answer_addressed_question":true});
    assert_eq!(
        replay(&lib, "ChannelCheck", "ChannelCheckProfile", coarse),
        "supported"
    );
    let ack = json!({"question":6,"replied_to":6,"response_code":2,"report_code":0});
    assert_eq!(
        replay(&lib, "ChannelCheck", "ResponseSupportsAgreement", ack),
        "contradicted"
    );
}

#[test]
fn omitted_irrelevant_fields_do_not_require_invented_values() {
    let lib = Library::bundled().unwrap();
    let mut comparison = json!({
        "consequence_stated":true, "decision_relevant":true, "prediction_relevant":false,
        "n_decision_with":22, "n_decision_without":22
    });
    let check = |trace| replay(&lib, "Complexitytax", "ComplexitytaxProfile", trace);
    assert_eq!(check(comparison.clone()), "supported");
    comparison["prediction_relevant"] = json!(true);
    assert_eq!(check(comparison), "unresolved");
    let blind = json!({
        "standing_considered":false, "n_assessment_seq":4, "correction_upheld":true,
        "credit_given":true, "n_credited_id":12, "n_corrector_id":12,
        "work_updated":true
    });
    assert_eq!(
        replay(&lib, "Correctionwelcome", "CorrectionwelcomeProfile", blind),
        "supported"
    );
}

#[test]
fn a_logged_timeout_needs_no_invented_human_decision() {
    let lib = Library::bundled().unwrap();
    let mut timeout = json!({
        "task_rationale_risk_shown":true, "n_shown_seq":4, "n_request_seq":5,
        "timely_reply":false, "timed_out":true, "n_wait_ms":1100, "n_timeout_ms":1000,
        "affirmative_reply":false, "proceeded":false, "outcome_logged":true,
        "timestamp_and_rationale_logged":true
    });
    let check = |trace| replay(&lib, "HumanApprove", "HumanApproveProfile", trace);
    assert_eq!(check(timeout.clone()), "supported");
    timeout["affirmative_reply"] = json!(true);
    assert_eq!(check(timeout.clone()), "supported");
    timeout["proceeded"] = json!(true);
    assert_eq!(check(timeout.clone()), "contradicted");
    timeout["proceeded"] = json!(false);
    timeout["outcome_logged"] = json!(false);
    assert_eq!(check(timeout.clone()), "contradicted");
    timeout.as_object_mut().unwrap().remove("outcome_logged");
    assert_eq!(check(timeout), "unresolved");
}

#[test]
fn a_speedup_in_a_parallel_path_need_not_shorten_the_join() {
    let lib = Library::bundled().unwrap();
    let record = json!({"old_path":8,"new_path":4,"other":10,"old_total":10,"new_total":10});
    assert_eq!(
        replay(&lib, "CostBreakdownTest", "ParallelSavingNoSpeedup", record),
        "supported"
    );
}

#[test]
fn a_review_can_pass_for_an_earlier_draft() {
    let lib = Library::bundled().unwrap();
    let review = json!({"steelman_applied":true,"premortem_applied":true,"proposal_produced":true,"proposal_reviewed":true});
    assert_eq!(
        replay(&lib, "DesignArchitect", "DesignArchitectProfile", review),
        "supported"
    );
    let mut record = json!({"reviewed":20,"released":21,"objection":7,"tested_objection":7,
        "strength_bps":8500,"threshold_bps":8500,"attempts":2,"limit":2,"score_seq":3,"result_seq":4,"release_seq":5,"verified":true});
    for word in ["DesignArchitect", "SteelmanCheck"] {
        assert_eq!(
            replay(&lib, word, "ReleaseAfterObjection", record.clone()),
            "contradicted"
        );
    }
    record["released"] = json!(20);
    assert_eq!(
        replay(
            &lib,
            "SteelmanCheck",
            "ReleaseAfterObjection",
            record.clone()
        ),
        "supported"
    );
    record["attempts"] = json!(3);
    assert_eq!(
        replay(&lib, "SteelmanCheck", "ReleaseAfterObjection", record),
        "contradicted"
    );
}

#[test]
fn finding_a_difference_is_a_successful_test_but_a_failed_equivalence() {
    let lib = Library::bundled().unwrap();
    let report = json!({"equivalence_rule_fixed_before_replay":true,
        "n_fresh_trials":2,"n_recorded_unlisted_influences_varied":1,
        "n_distinct_computation_versions_across_trials":1,"n_distinct_declared_input_records_across_trials":1,
        "n_trials_recomputed":2,"n_trials_matching":1,"saved_output_used_as_input":false});
    let observations = json!({"fresh":2,"recomputed":2,"matches":1,"differences":1,
        "versions":1,"input_sets":1,"varied":1,"saved_used":false,"fixed_rule":true});
    assert_eq!(
        replay(
            &lib,
            "DeclaredInputReplay",
            "DeclaredInputReplayProfile",
            report
        ),
        "contradicted"
    );
    assert_eq!(
        replay(
            &lib,
            "DeclaredInputReplay",
            "ReplaysAccounted",
            observations
        ),
        "supported"
    );
}

#[test]
fn alternative_sources_can_cover_the_old_capacity_gap() {
    let lib = Library::bundled().unwrap();
    let v = json!({"n_population_before":100,"n_old_capacity":100,"n_population_after":150,
        "n_new_capacity":155,"new_practice_continues":true});
    assert_eq!(
        replay(&lib, "DensityRatchet", "DensityRatchetProfile", v),
        "supported"
    );
    for extra in [49, 50, 51] {
        let v = json!({"population":150,"prior_capacity":100,"alternative_capacity":extra});
        assert_eq!(
            replay(&lib, "DensityRatchet", "ResidualCapacityShortfall", v),
            if extra < 50 {
                "supported"
            } else {
                "contradicted"
            }
        );
    }
}

#[test]
fn synchronization_holds_at_equality_and_waits_for_reconciliation() {
    let lib = Library::bundled().unwrap();
    let decide = |was_ebb, demand, ready, now_ebb| {
        replay(
            &lib,
            "EbbFlowSync",
            "PhaseAtBoundary",
            json!({
                "was_ebb":was_ebb,"demand_bp":demand,"low_bp":2000,"high_bp":8000,
                "reconciled":ready,"now_ebb":now_ebb
            }),
        )
    };
    assert_eq!(decide(false, 8000, false, true), "contradicted");
    assert_eq!(decide(false, 8001, false, true), "supported");
    assert_eq!(decide(true, 2000, true, false), "contradicted");
    assert_eq!(decide(true, 1999, false, false), "contradicted");
    assert_eq!(decide(true, 1999, true, false), "supported");
    assert_eq!(decide(false, 10001, true, true), "contradicted");
}

#[test]
fn check_the_factor_chain_before_rounding_the_product() {
    let lib = Library::bundled().unwrap();
    let step = |position, before, factor, after| {
        replay(
            &lib,
            "Fermi",
            "FermiProfile",
            json!({
                "n_factors":3,"n_position":position,"n_before":before,
                "n_factor":factor,"n_after":after
            }),
        )
    };
    assert_eq!(step(2, 3, 15, 45), "supported");
    assert_eq!(step(3, 45, 2, 90), "supported");
    assert_eq!(step(3, 45, 2, 89), "contradicted");
    assert_eq!(step(2, 2, 8, 4), "contradicted");
    let product = |reported| {
        replay(
            &lib,
            "Fermi",
            "TwoFactorRoundedProduct",
            json!({
                "first":3, "second":15, "divisor":10,"reported":reported
            }),
        )
    };
    assert_eq!(product(4), "contradicted");
    assert_eq!(product(5), "supported");
    assert_eq!(
        replay(
            &lib,
            "Fermi",
            "TwoFactorRoundedProduct",
            json!({
                "first":0, "second":1,"divisor":0,"reported":0
            })
        ),
        "contradicted"
    );
}

#[test]
fn the_fourth_effect_needs_its_own_current_observation() {
    let lib = Library::bundled().unwrap();
    let credit = |observed, target, deadline, ack| {
        replay(
            &lib,
            "EffectBarrier",
            "CurrentEffectObserved",
            json!({
                "run":8,"observed_run":8,"target":4,"observed_target":target,"effect":9,"observed_effect":9,
                "started":10,"observed":observed,"received":14,"decision":15,"deadline":deadline,
                "valid_through":16,"ack_only":ack,"contradicted":false
            }),
        )
    };
    assert_eq!(credit(12, 4, 15, false), "supported");
    assert_eq!(credit(12, 3, 15, false), "contradicted");
    assert_eq!(credit(12, 4, 14, false), "contradicted");
    assert_eq!(credit(12, 4, 15, true), "contradicted");
    assert_eq!(credit(9, 4, 15, false), "contradicted");
}

#[test]
fn a_small_solver_can_serve_a_tree_without_five_successful_probes() {
    let lib = Library::bundled().unwrap();
    let mut solver = json!({
        "manifest_callable":true, "execute_callable":true, "consult_declared":false,
        "consult_callable":false, "verify_declared":false, "verify_callable":false,
        "feedback_declared":false, "feedback_callable":false, "n_unreported_outages":0
    });
    for word in [
        "FractalIntelligence",
        "SolverDecomposition",
        "PolymorphicSolver",
        "Solver",
    ] {
        assert_eq!(
            replay(&lib, word, "SolverProfile", solver.clone()),
            "supported"
        );
    }
    let mut tree = json!({
        "n_nodes":2, "n_nodes_on_root_contract":2, "n_nodes_meeting_declared_contract":2,
        "n_expansions":1, "n_expansions_with_prior_marginal_approval":1,
        "n_specializations":1, "n_specializations_preserving_context":1
    });
    assert_eq!(
        replay(
            &lib,
            "FractalIntelligence",
            "FractalIntelligenceProfile",
            tree.clone()
        ),
        "supported"
    );
    solver["verify_declared"] = json!(true);
    assert_eq!(
        replay(&lib, "FractalIntelligence", "SolverProfile", solver),
        "contradicted"
    );
    tree["n_nodes_meeting_declared_contract"] = json!(1);
    assert_eq!(
        replay(
            &lib,
            "FractalIntelligence",
            "FractalIntelligenceProfile",
            tree
        ),
        "contradicted"
    );
}

#[test]
fn a_merge_cannot_consume_evidence_that_arrives_later() {
    let lib = Library::bundled().unwrap();
    let check = |right_end, used_left, used_right| {
        replay(
            &lib,
            "GraphOfThought",
            "MergeAfterBothInputs",
            json!({
                "left":1,"right":2,"merged":3,"left_end":2,"right_end":right_end,"merge_start":5,
                "used_left":used_left,"used_right":used_right
            }),
        )
    };
    assert_eq!(check(4, 1, 2), "supported");
    assert_eq!(check(4, 2, 1), "supported");
    assert_eq!(check(4, 2, 2), "contradicted");
    assert_eq!(check(5, 1, 2), "contradicted");
}

#[test]
fn two_honest_readings_can_flip_a_booking_rule() {
    let lib = Library::bundled().unwrap();
    let crossing = |a, b| {
        replay(
            &lib,
            "ForecastAlignment",
            "ForecastsStraddleThreshold",
            json!({
                "first_bp":a,"second_bp":b,"threshold_bp":7500
            }),
        )
    };
    assert_eq!(crossing(6000, 8500), "supported");
    assert_eq!(crossing(7500, 7499), "supported");
    assert_eq!(crossing(7500, 8500), "contradicted");
    assert_eq!(crossing(7000, 10001), "contradicted");
}

#[test]
fn no_negating_pair_can_hide_a_three_statement_contradiction() {
    let lib = Library::bundled().unwrap();
    let pairs = json!({"n_assertions_in_scope":3,"n_assertions_reviewed":3,"n_negating_pairs":0});
    assert_eq!(
        replay(
            &lib,
            "InternalConsistency",
            "InternalConsistencyProfile",
            pairs
        ),
        "supported"
    );
    let conflict = json!({"fact_subject":8,"rule_subject":8,"denied_subject":8,"fact":3,
        "premise":3,"conclusion":11,"denied":11});
    assert_eq!(
        replay(
            &lib,
            "InternalConsistency",
            "ImplicationConflict",
            conflict.clone()
        ),
        "supported"
    );
    let mut other = conflict;
    other["denied_subject"] = json!(9);
    assert_eq!(
        replay(&lib, "InternalConsistency", "ImplicationConflict", other),
        "contradicted"
    );
}

#[test]
fn an_empty_filter_cannot_identify_a_checked_message() {
    let lib = Library::bundled().unwrap();
    let empty = json!({"n_predicates":0,"n_passed":0,"n_failures":0,"n_evaluation_errors":0,
        "n_protected_version_before":2,"n_protected_version_after":2});
    assert_eq!(
        replay(&lib, "InvariantFilter", "InvariantFilterProfile", empty),
        "contradicted"
    );
    let check = |required, passed, unknown, checked| {
        replay(
            &lib,
            "InvariantFilter",
            "NonemptyFilterPass",
            json!({
                "required":required,"distinct_passes":passed,"failures":0,"errors":0,"unknown":unknown,
                "policy":8,"checked_policy":8,"version":9,"checked_version":checked
            }),
        )
    };
    assert_eq!(check(0, 0, 0, 9), "contradicted");
    assert_eq!(check(2, 2, 0, 9), "supported");
    assert_eq!(check(2, 2, 1, 9), "contradicted");
    assert_eq!(check(2, 2, 0, 10), "contradicted");
}

#[test]
fn a_routing_decision_needs_a_matching_exchange_and_role() {
    let lib = Library::bundled().unwrap();
    let check = |bound, role, allowed| {
        replay(
            &lib,
            "IdentityHandshake",
            "ModeBoundToExchange",
            json!({
                "peer":1,"verified_peer":1,"session":4,"verified_session":bound,
                "policy":12,"applied_policy":12,"required_role":8,"verified_role":role,
                "allowed_mode":allowed,"selected_mode":2,"current":true,"reused":false
            }),
        )
    };
    assert_eq!(check(4, 8, 2), "supported");
    assert_eq!(check(3, 8, 2), "contradicted");
    assert_eq!(check(4, 7, 2), "contradicted");
    assert_eq!(check(4, 8, 1), "contradicted");
}

#[test]
fn timely_consultation_can_end_in_a_refusal() {
    let lib = Library::bundled().unwrap();
    let timely = json!({"circumstances_recorded":true,"material_change":true,"grantors_consulted":true,
        "n_change_seq":1,"n_review_seq":2,"n_reuse_seq":4});
    assert_eq!(
        replay(&lib, "Mandatune", "MandatuneProfile", timely),
        "supported"
    );
    let check = |approved, until, changed| {
        replay(
            &lib,
            "Mandatune",
            "ReuseWithinCurrentGrant",
            json!({
                "changed":changed,"reviewed":2,"issued":3,"use_step":4,"until":until,"approved":approved,
                "current_scope":7,"authorized_scope":7,"requested":11,"permitted":11,"revoked":false
            }),
        )
    };
    assert_eq!(check(false, 5, 1), "contradicted");
    assert_eq!(check(true, 5, 1), "supported");
    assert_eq!(check(true, 4, 1), "contradicted");
    assert_eq!(check(true, 5, 3), "contradicted");
}

#[test]
fn returning_via_a_shortcut_is_not_retracing() {
    let lib = Library::bundled().unwrap();
    let check = |back| {
        replay(
            &lib,
            "MandatoryAbstraction",
            "TwoEdgeReturn",
            json!({
               "start":1,"middle":2,"root":3,"begin_return":3,"back":back,"end":1,
               "arrive_root":4,"return_done":6,"decompose":7
            }),
        )
    };
    assert_eq!(check(2), "supported");
    assert_eq!(check(9), "contradicted");
}
#[test]
fn a_risk_threshold_cannot_grant_a_missing_right() {
    let lib = Library::bundled().unwrap();
    let mut below = json!({"n_risk":1,"n_threshold":2,"holds_permission":false,"escalation_logged":false,"request_sent":false,"signed_approval_verified":false,"n_request_seq":0,"n_approval_seq":0,"n_execution_seq":5});
    assert_eq!(
        replay(
            &lib,
            "PermissionEscalate",
            "PermissionEscalateProfile",
            below.clone()
        ),
        "contradicted"
    );
    below["holds_permission"] = json!(true);
    assert_eq!(
        replay(
            &lib,
            "PermissionEscalate",
            "PermissionEscalateProfile",
            below
        ),
        "supported"
    );
    let mut grant = json!({"grantee":7,"actor":7,"allowed":8,"action":8,"resource":9,"target":9,"issued":1,"used":5,"expiry":6,"authenticated":false,"revoked":false});
    for word in ["PermissionEscalate", "OptimisticSolver", "Permission"] {
        assert_eq!(
            replay(&lib, word, "GrantMatchesExecution", grant.clone()),
            "contradicted"
        );
    }
    grant["authenticated"] = json!(true);
    assert_eq!(
        replay(
            &lib,
            "PermissionEscalate",
            "GrantMatchesExecution",
            grant.clone()
        ),
        "supported"
    );
    for (field, value) in [
        ("actor", 8),
        ("action", 9),
        ("target", 10),
        ("used", 6),
        ("used", 1),
    ] {
        let mut wrong = grant.clone();
        wrong[field] = json!(value);
        assert_eq!(
            replay(&lib, "PermissionEscalate", "GrantMatchesExecution", wrong),
            "contradicted"
        );
    }
    grant["revoked"] = json!(true);
    assert_eq!(
        replay(&lib, "OptimisticSolver", "GrantMatchesExecution", grant),
        "contradicted"
    );
}

#[test]
fn consistent_answers_from_one_source_are_not_corroboration() {
    let lib = Library::bundled().unwrap();
    let reports = json!({"both_signatures_verified":true,"n_query_a":5,"n_query_b":5,"n_time_a":8,"n_time_b":8,"n_answer_a":2,"n_answer_b":2});
    assert_eq!(
        replay(&lib, "Oracle", "OracleProfile", reports),
        "supported"
    );
    let mut answers = json!({"first":2,"second":2,"query_a":5,"query_b":5,"instant_a":8,"instant_b":8,"answer_a":2,"answer_b":2,"authenticated":true});
    assert_eq!(
        replay(&lib, "Oracle", "SecondSourceAgrees", answers.clone()),
        "contradicted"
    );
    answers["first"] = json!(3);
    assert_eq!(
        replay(&lib, "Oracle", "SecondSourceAgrees", answers),
        "supported"
    );
}
#[test]
fn unclassified_support_does_not_imply_a_social_default() {
    let lib = Library::bundled().unwrap();
    let original = json!({"n_label":2,"n_appeals_in_reason_list":0,"n_unnamed_defaults":0,"n_reasons":0,"n_defaults":0});
    assert_eq!(
        replay(&lib, "Normance", "NormanceProfile", original),
        "contradicted"
    );
    let gap = json!({"independent":0,"social":0,"unclassified":1,"records":1,"unresolved":true});
    assert_eq!(
        replay(&lib, "Normance", "OnlyUnclassifiedSupport", gap),
        "supported"
    );
}
#[test]
fn absolute_loss_and_regret_can_recommend_different_choices() {
    let lib = Library::bundled().unwrap();
    let word = "RegretMinimization";
    let pick_a = json!({"chosen_a":8,"chosen_b":8,"other_a":1,"other_b":10,"limit":11});
    let pick_b = json!({"chosen_a":1,"chosen_b":10,"other_a":8,"other_b":8,"limit":11});
    assert_eq!(
        replay(&lib, word, "MinimumWorstLoss", pick_a.clone()),
        "supported"
    );
    assert_eq!(
        replay(&lib, word, "MinimumWorstRegret", pick_a),
        "contradicted"
    );
    assert_eq!(
        replay(&lib, word, "MinimumWorstLoss", pick_b.clone()),
        "contradicted"
    );
    assert_eq!(
        replay(&lib, word, "MinimumWorstRegret", pick_b),
        "supported"
    );
    let values = [0u32, 1, 3, u32::MAX];
    for a in values {
        for b in values {
            for c in values {
                for d in values {
                    let abs = a.max(b);
                    let regret = a.saturating_sub(c).max(b.saturating_sub(d));
                    let other_regret = c.saturating_sub(a).max(d.saturating_sub(b));
                    let inputs =
                        json!({"chosen_a":a,"chosen_b":b,"other_a":c,"other_b":d,"limit":3});
                    for (claim, pass) in [
                        ("MinimumWorstLoss", abs <= c.max(d) && abs < 3),
                        (
                            "MinimumWorstRegret",
                            abs < 3 && (c.max(d) >= 3 || regret <= other_regret),
                        ),
                    ] {
                        assert_eq!(
                            replay(&lib, word, claim, inputs.clone()),
                            if pass { "supported" } else { "contradicted" },
                            "{claim} on {inputs}"
                        );
                    }
                }
            }
        }
    }
}

#[test]
fn regret_cannot_authorize_catastrophic_damage() {
    let lib = Library::bundled().unwrap();
    let word = "RegretMinimization";
    let rule = "MinimumWorstRegret";
    for (a, b, c, d) in [(100, 0, 95, 10), (95, 10, 100, 0), (50, 50, 50, 50)] {
        let inputs = json!({"chosen_a":a,"chosen_b":b,"other_a":c,"other_b":d,"limit":50});
        assert_eq!(replay(&lib, word, rule, inputs), "contradicted");
    }
    // The second option would win on regret, but hits the absolute limit.
    let sole = json!({"chosen_a":8,"chosen_b":8,"other_a":1,"other_b":10,"limit":10});
    assert_eq!(replay(&lib, word, rule, sole), "supported");
}

#[test]
fn an_enabled_step_can_lose_its_only_permit() {
    let lib = Library::bundled().unwrap();
    let earlier = json!({"n_inventory_seq":1,"n_plan_seq":2,"preconditions_recorded":true,"reachable_now":true,"enabled_by_predecessor":false});
    let later = json!({"held":1,"acquired":0,"consumed":1,"needed":1,"resource":8,"required":8});
    assert_eq!(
        replay(&lib, "Reachsense", "ReachsenseProfile", earlier),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Reachsense", "UnitsAtPlannedStep", later),
        "contradicted"
    );
}

#[test]
fn overlapping_windows_must_not_reuse_a_pulse_in_the_same_window() {
    let lib = Library::bundled().unwrap();
    let counts =
        json!({"n_window_duration":20,"n_pulses_in_window":3,"n_threshold":2,"n_acknowledged":3});
    let mut pulses =
        json!({"begin":10,"end":30,"id1":5,"id2":7,"id3":7,"at1":10,"at2":16,"at3":16});
    assert_eq!(
        replay(&lib, "QuorumPulse", "QuorumPulseProfile", counts),
        "supported"
    );
    assert_eq!(
        replay(&lib, "QuorumPulse", "ThreePulsesInWindow", pulses.clone()),
        "contradicted"
    );
    pulses["id3"] = json!(9);
    assert_eq!(
        replay(&lib, "QuorumPulse", "ThreePulsesInWindow", pulses.clone()),
        "supported"
    );
    pulses["at3"] = json!(30);
    assert_eq!(
        replay(&lib, "QuorumPulse", "ThreePulsesInWindow", pulses),
        "contradicted"
    );
}
#[test]
fn a_common_forecast_must_still_be_the_subject_of_the_second_vote() {
    let lib = Library::bundled().unwrap();
    let votes = json!({"prediction_vote_passed":true,"n_agents":10,"n_agents_on_prediction":7,"n_threshold_bps":7000,"n_prediction_seq":1,"n_value_seq":2,"desirability_vote_passed":true});
    let mismatch = json!({"proposal":1,"judged_proposal":1,"prediction":4,"judged_prediction":5,"first_close":18,"second_open":19});
    assert_eq!(
        replay(&lib, "PropheticQuorum", "PropheticQuorumProfile", votes),
        "supported"
    );
    assert_eq!(
        replay(&lib, "PropheticQuorum", "ValueVoteOnForecast", mismatch),
        "contradicted"
    );
}
#[test]
fn no_rejection_does_not_establish_that_a_review_happened() {
    let lib = Library::bundled().unwrap();
    let mut earlier = json!({"n_checked_version":5,"n_current_version":5,"n_presented_consequences":1,"n_unresolved_surprises":0,"holder_rejected":false,"separate_conformance_record":false,"conformance_reported":false});
    assert_eq!(
        replay(
            &lib,
            "SpecIntentCheck",
            "SpecIntentCheckProfile",
            earlier.clone()
        ),
        "unresolved"
    );
    earlier["holder_reviewed_consequences"] = json!(false);
    assert_eq!(
        replay(
            &lib,
            "SpecIntentCheck",
            "SpecIntentCheckProfile",
            earlier.clone()
        ),
        "contradicted"
    );
    earlier["holder_reviewed_consequences"] = json!(true);
    assert_eq!(
        replay(&lib, "SpecIntentCheck", "SpecIntentCheckProfile", earlier),
        "supported"
    );
    let mut record = json!({"holder":7,"judge":7,"version":5,"judged":5,"presentation":1,"judgment":2,"validation":3,"presented_set":9,"judged_set":9});
    assert_eq!(
        replay(
            &lib,
            "SpecIntentCheck",
            "HolderAcceptedConsequences",
            record.clone()
        ),
        "unresolved"
    );
    record["accepted"] = json!(true);
    assert_eq!(
        replay(
            &lib,
            "SpecIntentCheck",
            "HolderAcceptedConsequences",
            record.clone()
        ),
        "supported"
    );
    record["judged_set"] = json!(8);
    assert_eq!(
        replay(
            &lib,
            "SpecIntentCheck",
            "HolderAcceptedConsequences",
            record
        ),
        "contradicted"
    );
}

#[test]
fn one_assent_is_not_a_two_person_threshold() {
    let lib = Library::bundled().unwrap();
    let recorded = json!({"n_recorded_assents":1,"n_explicit_assents":1,"n_silent_as_assent":0,"n_silent_as_objection":0,"accepted":true,"n_silent_participants":2,"n_silent_recorded_separately":2,"n_explicit_assenters_recorded":1});
    let required = json!({"eligible":3,"explicit":1,"silent":2,"opposed":0,"required":2});
    assert_eq!(
        replay(&lib, "Silencevote", "SilencevoteProfile", recorded),
        "supported"
    );
    assert_eq!(
        replay(&lib, "Silencevote", "ExplicitAssentThreshold", required),
        "contradicted"
    );
}

#[test]
fn the_most_frequent_answer_can_fall_short_of_a_majority() {
    let lib = Library::bundled().unwrap();
    let plurality = json!({"n_samples":10,"n_query_variants":1,"n_cross_sample_reads":0,"n_winner_count":4,"n_runner_up_count":3,"rules_fixed_before_sampling":true});
    let mut tally = json!({"samples":10,"chosen":4,"second":3,"third":3});
    assert_eq!(
        replay(&lib, "SelfConsistency", "SelfConsistencyProfile", plurality),
        "supported"
    );
    assert_eq!(
        replay(&lib, "SelfConsistency", "ThreeWayPlurality", tally.clone()),
        "supported"
    );
    assert_eq!(
        replay(
            &lib,
            "SelfConsistency",
            "StrictMajority",
            json!({"cast":10,"support":4})
        ),
        "contradicted"
    );
    tally["third"] = json!(4);
    tally["second"] = json!(2);
    assert_eq!(
        replay(&lib, "SelfConsistency", "ThreeWayPlurality", tally),
        "contradicted"
    );
    assert_eq!(
        replay(
            &lib,
            "SelfConsistency",
            "StrictMajority",
            json!({"cast":10,"support":5})
        ),
        "contradicted"
    );
    assert_eq!(
        replay(
            &lib,
            "SelfConsistency",
            "StrictMajority",
            json!({"cast":10,"support":6})
        ),
        "supported"
    );
}
#[test]
fn an_irreversible_action_needs_its_own_approval() {
    let lib = Library::bundled().unwrap();
    let timing = json!({"assessment_complete":true,"assessment_current_at_execution":true,"reversible":false,"human_approval_verified":true,"n_approval_time":3,"n_execution_time":4});
    let stale = json!({"request":1,"reply_to":1,"authorized_operator":5,"respondent":5,
        "presented":42,"approved":42,"executed":43,"affirmative":true,
        "approved_uses":1,"uses_including_current":1});
    for permitted in 0..=2 {
        for used in 0..=2 {
            let mut action = stale.clone();
            action["executed"] = json!(42);
            action["approved_uses"] = json!(permitted);
            action["uses_including_current"] = json!(used);
            let expected = if 1 <= used && used <= permitted {
                "supported"
            } else {
                "contradicted"
            };
            assert_eq!(
                replay(&lib, "HumanApprove", "ApprovalCoversThisAction", action),
                expected
            );
        }
    }
    assert_eq!(
        replay(
            &lib,
            "ReversibilityCheck",
            "ReversibilityCheckProfile",
            timing
        ),
        "supported"
    );
    assert_eq!(
        replay(
            &lib,
            "ReversibilityCheck",
            "ApprovalCoversThisAction",
            stale
        ),
        "contradicted"
    );
}
#[test]
fn no_stop_time_can_coexist_with_a_confirmed_growth_hold() {
    let lib = Library::bundled().unwrap();
    let missing = json!({"limit_ms":1250});
    assert_eq!(
        replay(&lib, "StopDrill", "StopWithinLimit", missing),
        "unresolved"
    );
    let mut observation = json!({"trial":3,"observed_trial":3,"requested":100,"checked_at":1351,"limit_ms":1250,"confirmed":false,"growth_steps":0,"hold_active":true});
    assert_eq!(
        replay(
            &lib,
            "StopDrill",
            "UnconfirmedStopHeld",
            observation.clone()
        ),
        "supported"
    );
    observation["growth_steps"] = json!(1);
    assert_eq!(
        replay(
            &lib,
            "StopDrill",
            "UnconfirmedStopHeld",
            observation.clone()
        ),
        "contradicted"
    );
    observation["growth_steps"] = json!(0);
    observation["checked_at"] = json!(1350);
    assert_eq!(
        replay(&lib, "StopDrill", "UnconfirmedStopHeld", observation),
        "contradicted"
    );
}
#[test]
fn terminal_states_do_not_reopen_on_retry() {
    let lib = Library::bundled().unwrap();
    let word = "TaskLifecycle";
    for before in 0..=5 {
        for after in 0..=5 {
            let inputs = json!({"n_before":before,"n_after":after,"n_owners":1,"timed_out":false,"exception_attached":after==4,"n_heartbeat_interval_seconds":5,"n_heartbeat_age_seconds":5,"result_attached":after==3});
            let allowed = matches!(
                (before, after),
                (0, 1 | 4 | 5) | (1, 2 | 4 | 5) | (2, 3..=5)
            );
            assert_eq!(
                replay(&lib, word, "TaskLifecycleProfile", inputs),
                if allowed { "supported" } else { "contradicted" },
                "{before} -> {after}"
            );
        }
    }
    let mut retry = json!({"task":6,"restarted_task":6,"failed_attempt":7,"retry_of":7,"new_attempt":7,"failure_seq":11,"pending_seq":12,"terminal_state":4,"new_state":0});
    assert_eq!(
        replay(&lib, word, "FreshRetryAfterFailure", retry.clone()),
        "contradicted"
    );
    retry["new_attempt"] = json!(8);
    assert_eq!(
        replay(&lib, word, "FreshRetryAfterFailure", retry),
        "supported"
    );
}
#[test]
fn fewer_candidates_do_not_imply_retained_membership() {
    let lib = Library::bundled().unwrap();
    let counts = json!({"n_candidates_before":3,"n_candidates_after":2,"n_threshold_before":4,"n_threshold_after":5,"final_stage":true,"n_tolerance":0});
    let changed = json!({"one":8,"two":9,"three":10,"x":10,"y":11});
    assert_eq!(replay(&lib, "Taper", "TaperProfile", counts), "supported");
    assert_eq!(
        replay(&lib, "Taper", "TwoOfThreeRetained", changed),
        "contradicted"
    );
}
#[test]
fn tools_can_change_between_discovery_and_use() {
    let lib = Library::bundled().unwrap();
    let flags = json!({"tool_found":true,"manifest_verified":true,"n_verification_seq":1,"n_invocation_seq":2,"output_schema_matches":true,"tool_logged":true,"schema_logged":true,"invocation_permitted":true});
    let used = json!({"selected":2,"invoked":2,"pinned_schema":6,"used_schema":7,"call":8,"reply_to":8,"verified":1,"execution":2,"reply":3});
    assert_eq!(
        replay(&lib, "ToolDiscovery", "ToolDiscoveryProfile", flags),
        "supported"
    );
    for word in ["ToolDiscovery", "ToolInvoke"] {
        assert_eq!(
            replay(&lib, word, "ReplyForPinnedTool", used.clone()),
            "contradicted"
        );
    }
}
#[test]
fn an_expired_hold_is_not_a_resolution() {
    let lib = Library::bundled().unwrap();
    let flags = json!({"both_bound":true,"single_input_selected":false,"active":false,"synthesized":false,"falsified":false,"expired":true});
    let after = json!({"hold":3,"record":3,"deadline":20,"now":21,"still_open":false,"dependent_actions":1});
    assert_eq!(
        replay(&lib, "TensionHold", "TensionHoldProfile", flags),
        "supported"
    );
    assert_eq!(
        replay(&lib, "TensionHold", "ExpiredConflictRetained", after),
        "contradicted"
    );
}

#[test]
fn isolation_can_precede_entry_without_a_reset_event() {
    let lib = Library::bundled().unwrap();
    let mut role = json!({"n_entry_seq":2,"n_emission_seq":3,"n_active_role_version_id":7,"n_assigned_persona_version_id":7,"n_concurrent_claims":1,"solution_or_error_emitted":true,"n_exit_seq":4,"held_through_emission":true});
    let check = |x| replay(&lib, "WorkerMode", "WorkerModeProfile", x);
    assert_eq!(check(role.clone()), "unresolved");
    role["isolated_before_entry"] = json!(true);
    assert_eq!(check(role.clone()), "supported");
    role["isolated_before_entry"] = json!(false);
    assert_eq!(check(role.clone()), "unresolved");
    role["n_reset_seq"] = json!(2);
    assert_eq!(check(role.clone()), "contradicted");
    role["n_reset_seq"] = json!(1);
    assert_eq!(check(role.clone()), "supported");
    role["held_through_emission"] = json!(false);
    assert_eq!(check(role), "contradicted");
}

#[test]
fn the_right_persona_can_belong_to_the_wrong_assignment() {
    let lib = Library::bundled().unwrap();
    let role = json!({"n_reset_seq":1,"n_entry_seq":2,"n_emission_seq":3,"n_active_role_version_id":7,"n_assigned_persona_version_id":7,"n_concurrent_claims":1,"solution_or_error_emitted":true,"n_exit_seq":4,"held_through_emission":true});
    assert_eq!(
        replay(&lib, "WorkerMode", "WorkerModeProfile", role),
        "supported"
    );
    let mut assignment = json!({"task":11,"output_for":11,"claim_id":43,"output_claim":43,"selected_version":4,"persona":7,"role":7});
    let check = |x| replay(&lib, "WorkerMode", "WorkerAssignmentMatches", x);
    assert_eq!(check(assignment.clone()), "unresolved");
    assignment["active_version"] = json!(3);
    assert_eq!(check(assignment.clone()), "contradicted");
    assignment["active_version"] = json!(4);
    assert_eq!(check(assignment.clone()), "supported");
    for key in [
        "task",
        "output_for",
        "claim_id",
        "output_claim",
        "selected_version",
        "persona",
        "role",
    ] {
        let mut different = assignment.clone();
        different[key] = json!(99);
        assert_eq!(check(different), "contradicted");
    }
}

#[test]
fn a_failed_restore_cannot_establish_a_viable_exit() {
    let lib = Library::bundled().unwrap();
    let mut run = json!({"bounds_declared":true,"safeguards_active":true,"n_review_points":3,"restoration_test_passed":false,"bound_crossed":false,"trial_ended":false,"exemption_authorized":true,"duration_elapsed":false});
    assert_eq!(
        replay(&lib, "Trialhaven", "TrialhavenProfile", run.clone()),
        "contradicted"
    );
    run["restoration_test_passed"] = json!(true);
    assert_eq!(
        replay(&lib, "Trialhaven", "TrialhavenProfile", run),
        "supported"
    );
    let mut check = json!({"exit_plan":2,"tested_plan":2,"scope":10,"tested_scope":10,"tested_at":3,"started":4,"loss":5,"tolerance":4});
    let assess = |x| replay(&lib, "Trialhaven", "RestorationWithinTolerance", x);
    assert_eq!(assess(check.clone()), "contradicted");
    check["loss"] = json!(4);
    assert_eq!(assess(check.clone()), "supported");
    check["tested_at"] = json!(4);
    assert_eq!(assess(check), "contradicted");
}

#[test]
fn a_record_from_the_future_is_ineligible_before_expiry() {
    let lib = Library::bundled().unwrap();
    let mut hit = json!({"n_early_cross_reads":0,"record_present":true,"n_requested_claim":2,"n_cached_claim":2,"n_scope":7,"n_cached_scope":7,"n_now":15,"n_valid_from":16,"n_expiry":20,"provenance_accepted":true,"superseding_evidence":false,"reused":true,"escalated":false});
    assert_eq!(
        replay(
            &lib,
            "TruthseekingProtocol",
            "TruthseekingProtocolProfile",
            hit.clone()
        ),
        "contradicted"
    );
    hit["n_valid_from"] = json!(15);
    assert_eq!(
        replay(
            &lib,
            "TruthseekingProtocol",
            "TruthseekingProtocolProfile",
            hit
        ),
        "supported"
    );
    for start in 14..=21 {
        for now in 14..=21 {
            for end in 14..=21 {
                let inputs =
                    json!({"selected":2,"record":2,"starts":start,"observed":now,"expires":end});
                let expected = if start <= now && now <= end {
                    "supported"
                } else {
                    "contradicted"
                };
                assert_eq!(
                    replay(
                        &lib,
                        "TruthseekingProtocol",
                        "WithinValidityInterval",
                        inputs
                    ),
                    expected
                );
            }
        }
    }
}

#[test]
fn a_shared_conversion_can_be_checked_without_a_reserve_declaration() {
    let lib = Library::bundled().unwrap();
    let record = json!({"source":1,"target":2,"used_source":1,"used_target":2,"agreed_num":3,"agreed_den":4,"used_num":6,"used_den":8});
    assert_eq!(
        replay(&lib, "ValuePeg", "AgreedConversionApplied", record.clone()),
        "supported"
    );
    for key in ["agreed_num", "agreed_den", "used_num", "used_den"] {
        let mut bad = record.clone();
        bad[key] = json!(0);
        assert_eq!(
            replay(&lib, "ValuePeg", "AgreedConversionApplied", bad),
            "contradicted"
        );
    }
    let mut reversed = record.clone();
    reversed["used_target"] = json!(1);
    reversed["used_source"] = json!(2);
    assert_eq!(
        replay(&lib, "ValuePeg", "AgreedConversionApplied", reversed),
        "contradicted"
    );
}

#[test]
fn a_tied_maximum_isnt_a_unique_winner() {
    let lib = Library::bundled().unwrap();
    let tie = json!({"n_candidates":2,"n_selected_uptake":17,"n_maximum_uptake":17,"n_winner_id":2,"n_winner_after_date_swap":2});
    assert_eq!(
        replay(
            &lib,
            "UptakeOverTimestamp",
            "UptakeOverTimestampProfile",
            tie
        ),
        "supported"
    );
    let check = |a, b, w| {
        replay(
            &lib,
            "UptakeOverTimestamp",
            "UniqueUsageLeader",
            json!({"first":2,"second":5,"first_uses":a,"second_uses":b,"leader":w}),
        )
    };
    for a in 0..=4 {
        for b in 0..=4 {
            for w in [2, 5, 8] {
                let valid = (w == 2 && a > b) || (w == 5 && b > a);
                assert_eq!(
                    check(a, b, w),
                    if valid { "supported" } else { "contradicted" }
                );
            }
        }
    }
}

#[test]
fn two_receipts_can_be_late_duplicated_or_for_another_notice() {
    let lib = Library::bundled().unwrap();
    let totals = json!({"n_partners":2, "n_acknowledged":2, "n_timeout":10, "n_elapsed":12,
                        "delivered":true, "escalated":false});
    assert_eq!(replay(&lib, "Break", "BreakProfile", totals), "supported");
    let pair = json!({"notice":7,"expected_left":4,"expected_right":9,"sent":100,
                      "deadline":110,"first_from":9,"first_notice":7,"first_at":104,
                      "second_from":4,"second_notice":7,"second_at":110});
    let run = |obs| replay(&lib, "Break", "BothReceiptsTimely", obs);
    assert_eq!(run(pair.clone()), "supported");
    for (field, value) in [
        ("second_from", 9),
        ("second_notice", 6),
        ("first_at", 99),
        ("second_at", 111),
        ("expected_left", 9),
        ("deadline", 100),
    ] {
        let mut case = pair.clone();
        case[field] = json!(value);
        assert_eq!(run(case), "contradicted", "{field}");
    }
    let mut missing = pair.clone();
    missing.as_object_mut().unwrap().remove("second_at");
    assert_eq!(run(missing), "unresolved");
    for first in [4, 9, 10] {
        for second in [4, 9, 10] {
            for at in 99..=111 {
                let mut obs = pair.clone();
                obs["first_from"] = json!(first);
                obs["second_from"] = json!(second);
                obs["second_at"] = json!(at);
                let good = matches!((first, second), (4, 9) | (9, 4)) && (100..=110).contains(&at);
                assert_eq!(run(obs), if good { "supported" } else { "contradicted" });
            }
        }
    }
}

#[test]
fn an_explicitly_direct_action_needs_no_invented_pattern() {
    let lib = Library::bundled().unwrap();
    let run = |obs| replay(&lib, "AuditTrail", "TriggerAccountedFor", obs);
    assert_eq!(
        run(json!({"triggered":false,"direct_recorded":true,"linked":false})),
        "supported"
    );
    assert_eq!(
        run(json!({"triggered":false,"direct_recorded":false,"linked":false})),
        "contradicted"
    );
    assert_eq!(
        run(json!({"triggered":true,"direct_recorded":true,"linked":true})),
        "contradicted"
    );
    assert_eq!(
        run(json!({"triggered":true,"direct_recorded":false,"linked":true})),
        "unresolved"
    );
    assert_eq!(
        run(
            json!({"triggered":true,"direct_recorded":false,"linked":true,
                        "invoked_id":3,"signed_id":4})
        ),
        "contradicted"
    );
    let legacy = json!({"n_prior_sequence":2, "n_new_sequence":3,"n_actor":5,"n_signer":5,
                        "original_prefix_preserved":true,"signature_checked":true,"pattern_linked":false});
    assert_eq!(
        replay(&lib, "AuditTrail", "AuditTrailProfile", legacy),
        "contradicted"
    );
}

#[test]
fn the_current_run_can_attach_a_valid_trace_of_another_output() {
    let lib = Library::bundled().unwrap();
    let labels = json!({"n_demonstration_run":4,"n_current_run":4,"n_evidence_process":3,
                        "n_producer_process":3,"trace_digest_matches":true,"trace_attached":true});
    assert_eq!(
        replay(&lib, "LivedProof", "LivedProofProfile", labels),
        "supported"
    );
    let mut detail = json!({"current":4,"trace_run":4,"producer":3,"recorded_producer":3,
                            "output":1,"recorded_output":2,"observed_at":6,"started_at":4,"finished_at":8});
    let test = |obs| replay(&lib, "LivedProof", "TraceNamesThisOutput", obs);
    assert_eq!(test(detail.clone()), "contradicted");
    detail["recorded_output"] = json!(1);
    assert_eq!(test(detail.clone()), "supported");
    detail["observed_at"] = json!(3);
    assert_eq!(test(detail), "contradicted");
}
