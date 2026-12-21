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
