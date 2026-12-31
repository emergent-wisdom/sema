use sema_claims::{Library, CLAIMS, LINKS};
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};

#[test]
fn review_cases_match_the_recorded_interpretations() {
    let library = Library::bundled().unwrap();
    let mut reviewed = BTreeSet::new();
    for line in include_str!("../reviews.jsonl").lines() {
        let item: Value = serde_json::from_str(line).unwrap();
        let id = item["claim"].as_str().unwrap();
        assert!(reviewed.insert(id.to_owned()));
        for (case, expected) in [("accept", true), ("reject", false)] {
            let query = json!({"claim":id,"inputs":item[case]["inputs"]});
            let result = library.check(&query.to_string(), false).unwrap();
            assert_eq!(result["predicate_result"], expected, "{id} {case}");
            assert_eq!(result["missing"], json!([]));
        }
    }
    assert_eq!(reviewed.len(), library.claims().count());
    for line in include_str!("regressions.jsonl").lines() {
        let case: Value = serde_json::from_str(line).unwrap();
        let query = json!({"claim":case["claim"],"inputs":case["inputs"]});
        let result = library.check(&query.to_string(), false).unwrap();
        assert_eq!(result["predicate_result"], case["expected"], "{case}");
        assert_eq!(result["missing"], json!([]));
    }
}

#[test]
fn positive_and_negative_evidence_for_every_claim() {
    let library = Library::bundled().unwrap();
    let mut cases: BTreeMap<String, BTreeSet<bool>> = BTreeMap::new();
    for line in include_str!("examples.jsonl").lines() {
        let row: Value = serde_json::from_str(line).unwrap();
        let name = row["claim"].as_str().unwrap();
        let expected = row["expected"].as_bool().unwrap();
        let args = json!({"claim":name,"inputs":row["inputs"]});
        let response = library.check(&args.to_string(), false).unwrap();
        assert_eq!(response["predicate_result"], expected, "{name}");
        assert_eq!(response["missing"], json!([]));
        assert_eq!(response["binding_checked"], false);
        assert_eq!(response["action_authorized"], false);
        assert_eq!(response["inputs_authenticated"], false);
        cases.entry(name.into()).or_default().insert(expected);
        // Hiding one field may settle a short-circuited gate or leave it open.
        // It must never flip a fully specified answer.
        for key in args["inputs"].as_object().unwrap().keys() {
            let mut partial = args.clone();
            partial["inputs"].as_object_mut().unwrap().remove(key);
            let result = library.check(&partial.to_string(), false).unwrap();
            assert_eq!(result["missing"], json!([key]));
            assert!(result["predicate_result"].is_null() || result["predicate_result"] == expected);
        }
    }
    for c in library.claims() {
        assert_eq!(
            cases.get(&c.rule.id).map(BTreeSet::len),
            Some(2),
            "{}",
            c.rule.name
        );
    }
    assert_eq!(cases.len(), library.claims().count());
}

#[test]
fn many_to_many_without_a_default_or_merged_verdict() {
    let lib = Library::bundled().unwrap();
    let word = lib.for_word("Brakefade").unwrap();
    let links = word["claims"].as_array().unwrap();
    assert!(links.len() >= 4);
    assert!(word.get("predicate_result").is_none());
    let reverse = lib.lookup("RollbackSlower").unwrap();
    let bindings = reverse["bindings"].as_array().unwrap();
    assert!(bindings.len() >= 2);
    let inputs = json!({"same_target":true,"before_ms":1500,"after_ms":1700});
    let request = |v: &Value| json!({"definition":v["definition"],"claim":v["claim"],"binding":v["binding"],"inputs":inputs});
    for l in bindings {
        let r = lib.check(&request(l).to_string(), true).unwrap();
        assert_eq!(r["state"], "supported");
        assert_eq!(r["binding_checked"], true);
        assert_eq!(r["definition_verification"], "incomplete");
        assert_eq!(r["dependencies_evaluated"], false);
    }
    let valid = request(&bindings[0]);
    for key in ["definition", "claim", "binding"] {
        let mut wrong = valid.clone();
        wrong[key] = json!("bad");
        assert!(lib.check(&wrong.to_string(), true).is_err());
        wrong.as_object_mut().unwrap().remove(key);
        assert!(lib.check(&wrong.to_string(), true).is_err());
    }
    let mut swapped = valid.clone();
    swapped["definition"] = bindings[1]["definition"].clone();
    assert!(lib.check(&swapped.to_string(), true).is_err());
    let mut repeat = valid;
    repeat["inputs"].as_object_mut().unwrap().remove("after_ms");
    assert_eq!(
        lib.check(&repeat.to_string(), true).unwrap()["state"],
        "unresolved"
    );
}

#[test]
fn separate_release_cycles_and_stale_reviews() {
    let solo = Library::load(CLAIMS, "").unwrap();
    assert_eq!(solo.stats()["bindings"], 0);
    let first = LINKS.lines().next().unwrap();
    let second = LINKS.lines().nth(1).unwrap();
    let one = Library::load(CLAIMS, first).unwrap();
    let two = Library::load(CLAIMS, &format!("{first}\n{second}")).unwrap();
    let a = one.links().next().unwrap();
    assert_eq!(a.binding, two.links().next().unwrap().binding);
    assert_eq!(a.claim, solo.claim(&a.claim).unwrap().rule.id);
    let mut updated: Value = serde_json::from_str(first).unwrap();
    updated["boundary"] = json!("Recheck the source measurements independently.");
    let changed = Library::load(CLAIMS, &updated.to_string()).unwrap();
    let b = changed.links().next().unwrap();
    assert_ne!(a.binding, b.binding);
    assert_eq!(a.definition, b.definition);
    assert_eq!(a.claim, b.claim);
    assert!(Library::load(CLAIMS, &format!("{first}\n{first}")).is_err());
    updated["claim"] = json!("claim:Missing");
    assert!(Library::load(CLAIMS, &updated.to_string()).is_err());
    assert!(Library::load(
        &CLAIMS.replacen("claims preview", "claims preview ", 1),
        LINKS
    )
    .is_err());
    let mut invalid: Value = serde_json::from_str(CLAIMS.lines().next().unwrap()).unwrap();
    invalid["scope"] = json!("This would change the meaning of the check.");
    assert!(Library::load(&invalid.to_string(), "").is_err());
    assert!(one.for_word(&format!("{}0", a.definition)).is_err());
}

#[test]
fn malformed_evidence_is_never_an_empty_or_unpinned_observation() {
    let lib = Library::bundled().unwrap();
    let base = r#"{"claim":"NoExternalWrites","inputs":{"n_external_writes":0}}"#;
    assert!(lib.check(base, true).is_err());
    for v in ["-1", "null", "1.0", "true", "4294967296", r#""0""#, "[]"] {
        assert!(lib
            .check(&base.replace(":0}", &format!(":{v}}}")), false)
            .is_err());
    }
    for bad in [
        r#""n_external_writes":1,"n_external_writes":0"#,
        r#""untrusted_field":0"#,
        r#""n_external_writes":0,"n_external_writ\u0065s":1"#,
    ] {
        assert!(lib
            .check(&base.replace(r#""n_external_writes":0"#, bad), false)
            .is_err());
    }
    for extra in [
        r#""definition":"""#,
        r#""binding":null"#,
        r#""binding":"""#,
        r#""claim":"NoExternalWrites""#,
        r#""action_authorized":true"#,
    ] {
        assert!(lib
            .check(&format!("{{{extra},{}", &base[1..]), false)
            .is_err());
    }
    assert!(lib.check(&" ".repeat(65537), false).is_err());
    assert!(lib.lookup("claim:NoExternalWrites#mh:SHA-256:00").is_err());
    assert!(lib.for_word("Brakefade#764a").is_err());
}
