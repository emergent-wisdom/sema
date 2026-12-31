use sema_claims::{decision::Inputs, language::compile};
fn read(src: &str, facts: &str) -> Option<bool> {
    let program = compile(&format!("claims preview\n{src}\nreport Result")).unwrap();
    let input: Inputs = serde_json::from_str(facts).unwrap();
    program.evaluate(&input).unwrap().0
}

#[test]
fn syntax_and_authority() {
    for s in [
        "",
        "claims 1\nobserve X yes no\naction A requires X",
        "claims preview\ninput done bool\naction Approve requires done",
        "claims preview\ninput receipt string\nreport receipt",
        "claims preview\ninput amount u32\nreport amount",
        "claims preview\ninput input bool\nreport input",
        "claims preview\ninput X bool\ninput X bool\nreport X",
        "claims preview\ninput X bool\nreport X\ninput Y u32",
        "claims preview\ninput User bool\nreport User\nreport User",
        "claims preview\ninput X bool\ninput Extra bool\nreport X",
        "claims preview\ninput X bool\ntest Y = X == 0\nreport Y",
        "claims preview\ninput X u32\nclaim Y = not X\nreport Y",
        "claims preview\ninput X bool\nclaim Y = all X\nreport Y",
        "claims preview\ninput X u32\ntest Y = X == 01\nreport Y",
        "claims preview\ninput X u32\ntest Y = X == 4294967296\nreport Y",
        "claims preview\ninput X u32\ntest Y = X == -1\nreport Y",
        "claims preview\ninput X u32\nlet N = X / 2\ntest Y = N == 0\nreport Y",
        "claims preview\ninput X bool\nclaim A = any X B\nclaim B = not A\nreport A",
        "claims preview\ninput X bool\nclaim A = not X\ninput Y bool\nclaim B = all A Y\nreport B",
        "claims preview\ninput X bool\nclaim Y = not X\u{0000}\nreport Y",
        "claims preview\ninput X bool\nclaim Y = not X\nreport Y 💬",
    ] {
        assert!(compile(s).is_err(), "unexpectedly accepted {s}")
    }
    assert!(compile(&" ".repeat(32769)).is_err());
    let branches = (1..=16).fold("claims preview\ninput T0 bool\n".to_string(), |s, n| {
        format!("{s}claim T{n} = all T{prev} T{prev}\n", prev = n - 1)
    });
    assert!(compile(&(branches + "report T16")).is_err());
    let depth = (1..=48).fold("claims preview\ninput T0 bool\n".to_string(), |s, n| {
        format!("{s}claim T{n} = not T{prev}\n", prev = n - 1)
    });
    assert!(compile(&format!("{depth}report T48")).is_ok());
    assert!(compile(&(depth + "claim T49 = not T48\nreport T49")).is_err());
}

#[test]
fn bounds_and_natural_subtraction() {
    let code = "input n u32\nlet sq = n * n\nlet fourth = sq * sq";
    let at_limit = format!("{code}\ntest Result = fourth > sq");
    assert_eq!(read(&at_limit, r#"{"n":4294967295}"#), Some(true));
    let large = format!(
        "claims preview\n{code}\nlet fifth = fourth * n\ntest Result = fifth != 0\nreport Result"
    );
    assert!(compile(&large).unwrap_err().contains("overflow"));
    assert_eq!(
        read(
            "input n u32\nlet remain = 10 - n\ntest Result = remain == 0",
            r#"{"n":20}"#
        ),
        Some(true)
    );
    assert_eq!(
        read(
            "input n u32\nlet sum = n + 1\ntest Result = sum > n",
            r#"{"n":4294967295}"#
        ),
        Some(true)
    );
}

#[test]
fn missing_is_not_false() {
    let branch = "input a bool\ninput n u32\ntest b = n > 1\nclaim Result = any a b";
    assert_eq!(read(branch, r#"{"a":true}"#), Some(true));
    assert_eq!(read(branch, r#"{"a":false}"#), None);
    assert_eq!(read(branch, r#"{"n":1,"a":false}"#), Some(false));
    assert_eq!(read("input a bool\nclaim Result = not a", "{}"), None);
    // Conservative evaluator. Repeated occurrences of the same missing slot
    // are not solved symbolically, even when the answer follows by identity.
    assert_eq!(read("input n u32\ntest Result = n == n", "{}"), None);
}
