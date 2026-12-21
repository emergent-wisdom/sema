//! Compile the reviewed, pinned Rattle expression subset into native functions.
//! Only repository inputs participate. The installed runtime never compiles
//! code from a peer, a workspace, an environment variable or an external file.
#[path = "src/json.rs"]
mod json;

use json::{parse, quote, Value};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::fmt::Write;
use std::path::Path;
use std::{env, fs};

const BOOTSTRAP_RULES: &str = "../verification/rattle/variants.jsonl";
const BOOTSTRAP_CARDS: &str = "../data/vocabulary";
const COVERAGE: &str = "../verification/rattle/coverage.jsonl";
const SKILL_COVERAGE: &str = "../verification/rattle/skills/coverage.jsonl";
const SKILL_RULES: &str = "../verification/rattle/skills/variants.jsonl";
const SKILL_CARDS: &str = "../libraries/agent-skills/cards.jsonl";
// Updating these pins requires reviewing the source and replaying verification.
const BOOTSTRAP_RULE_PIN: &str = "a7141d2f5bea994c2641160716c6a1567a8c036075929bc26a46514af5630b9a";
const BOOTSTRAP_CATALOG_PIN: &str =
    "482cc561795ac13aaedc0972e654e1ef17f0d8cdc4d1d538fd2a714694ac4047";
// Clause reviews are annotations. Changing them does not change peer identities.
const COVERAGE_PIN: &str = "fb4b165024b4fb3182b7d82ab48c51501ba30cf9ae5fe8352cdf94d725222396";

const SKILL_COVERAGE_PIN: &str = "b8780b1a3e02c8d83e453d2b3c9c4934da8fbc4f82d56b75772c68d70e6bbd2b";
const SKILL_CARDS_PIN: &str = "aaede38e209dbf5688b790862f6dc6c92aa285a0c1448775de5153bc2ed12274";
const SKILL_RULE_PIN: &str = "6b077cbad21e29b5c92c2e3fc18e9c7a82d66901705a1907bd4acb19ea12c5e4";
const SKILL_CATALOG_PIN: &str = "f233a60509baacdfb4e39ef9cc59e9480fe4b038f2dfa3f91cf51a4c9a9b28f7";

fn digest(input: &str) -> String {
    format!("{:x}", Sha256::digest(input.as_bytes()))
}

fn text<'a>(obj: &'a Value, key: &str) -> &'a str {
    obj.get(key)
        .and_then(Value::text)
        .unwrap_or_else(|| panic!("missing {key}"))
}

// An input's position is part of the verified variant. Derive the call site
// and validate the function signature together, including argument order.
fn emit(handle: &str, rule: &Value, id: usize, functions: &mut String, cases: &mut String) {
    let name = format!("check_{}", handle.to_ascii_lowercase());
    assert_eq!(text(rule, "function"), name);
    let Some(Value::Obj(inputs)) = rule.get("inputs") else {
        panic!("missing {name} schema")
    };
    let mut args = Vec::new();
    let mut params = Vec::new();
    let mut terms = Vec::new();
    for (i, (key, ty)) in inputs.iter().enumerate() {
        let ty = ty.text().expect("expected primitive input type");
        args.push(match ty {
            "bool" => format!("a[{i}] != 0"),
            "u32" => format!("a[{i}]"),
            _ => panic!("unknown type in {name}"),
        });
        params.push(format!("v_{key}: {ty}"));
        terms.push(format!("v_{key}"));
    }
    let source = text(rule, "rattle");
    let sig = format!("pub fn {name}({}) -> bool", params.join(", "));
    let head = format!(
        "#[total]\n{sig}\n    ensures {{ result ≡ specs.{name} {} }}\n{{\n    ",
        terms.join(" ")
    );
    let body = source
        .strip_prefix(&head)
        .and_then(|s| s.strip_suffix("\n}\n"))
        .unwrap_or_else(|| panic!("unsupported contract form in {name}"));
    assert!(
        body.bytes()
            .all(|c| c.is_ascii_alphanumeric() || b" _!&|()+*-<=>".contains(&c)),
        "unexpected expression in {name}"
    );
    writeln!(functions, "{sig} {{ {body} }}").unwrap();
    writeln!(cases, "{id} => {name}({}),", args.join(", ")).unwrap();
}

fn compile(name: &str, cards: &[Value], source: &str, rule_pin: &str, catalog_pin: &str) {
    let variants =
        fs::read_to_string(source).unwrap_or_else(|e| panic!("Cannot read {source}: {e}"));
    assert_eq!(
        digest(&variants),
        rule_pin,
        "{name} Rattle rule set changed"
    );
    // Rattle crates stay in verification order. The lookup table, function
    // indices and catalog digest all follow the same byte-sorted handle order.
    let mut rules = BTreeMap::new();
    for line in variants.lines() {
        let row = parse(line).expect("invalid variant");
        let handle = text(&row, "handle").to_owned();
        assert!(rules.insert(handle, row).is_none(), "{name} duplicate rule");
    }
    let count = cards.len();
    let exports: BTreeMap<_, _> = cards
        .iter()
        .map(|card| (text(card, "handle"), card))
        .collect();
    assert_eq!(exports.len(), count, "{name} duplicate card");
    assert_eq!(
        rules.len(),
        count,
        "Every {name} card needs one verified rule"
    );
    let mut catalog = String::new();
    let mut functions = String::new();
    let mut cases = String::new();
    for (i, (handle, card)) in exports.into_iter().enumerate() {
        let row = rules
            .get(handle)
            .unwrap_or_else(|| panic!("missing rule for {handle}"));
        let rule = row.get("variant").expect("missing variant");
        assert_eq!(
            text(card, "sema_id"),
            text(rule, "ref"),
            "stale rule for {handle}"
        );
        let hash = digest(&rule.encode());
        assert_eq!(
            hash,
            text(row, "variant_sha256"),
            "invalid rule digest for {handle}"
        );
        emit(handle, rule, i, &mut functions, &mut cases);
        writeln!(
            catalog,
            "{{\"handle\":{},\"bootstrap\":{},\"variant\":{},\"variant_sha256\":{}}}",
            quote(handle),
            card.encode(),
            rule.encode(),
            quote(&hash)
        )
        .unwrap();
    }
    assert_eq!(
        digest(&catalog),
        catalog_pin,
        "{name} catalog differs from the verified edition"
    );
    let out = env::var_os("OUT_DIR").unwrap();
    let output = Path::new(&out);
    writeln!(
        functions,
        "pub const COUNT: usize = {count};\npub const DIGEST: &str = {catalog_pin:?};"
    )
    .unwrap();
    writeln!(functions,"pub fn run(id: usize, a: &[u32]) -> bool {{ match id {{ {cases} _ => unreachable!(\"invalid card index\") }} }}").unwrap();
    fs::write(output.join(format!("{name}.jsonl")), catalog).unwrap();
    fs::write(output.join(format!("{name}.rs")), functions).unwrap();
}

fn main() {
    for input in [
        BOOTSTRAP_CARDS,
        BOOTSTRAP_RULES,
        COVERAGE,
        SKILL_COVERAGE,
        SKILL_CARDS,
        SKILL_RULES,
        "src/json.rs",
    ] {
        println!("cargo:rerun-if-changed={input}");
    }
    for (path, pin, variable) in [
        (COVERAGE, COVERAGE_PIN, "SEMA_COVERAGE_SHA256"),
        (
            SKILL_COVERAGE,
            SKILL_COVERAGE_PIN,
            "SEMA_SKILL_COVERAGE_SHA256",
        ),
    ] {
        let data = fs::read_to_string(path).expect("missing clause reviews");
        assert_eq!(digest(&data), pin, "coverage changed in {path}");
        println!("cargo:rustc-env={variable}={pin}");
    }
    let mut bootstrap = Vec::new();
    for entry in fs::read_dir(BOOTSTRAP_CARDS).expect("missing Bootstrap exports") {
        let path = entry.unwrap().path();
        if path.extension().is_some_and(|s| s == "json") {
            let card = parse(&fs::read_to_string(&path).unwrap()).expect("invalid Bootstrap card");
            assert_eq!(path.file_stem().unwrap(), text(&card, "handle"));
            bootstrap.push(card);
        }
    }
    compile(
        "bootstrap",
        &bootstrap,
        BOOTSTRAP_RULES,
        BOOTSTRAP_RULE_PIN,
        BOOTSTRAP_CATALOG_PIN,
    );
    let source = fs::read_to_string(SKILL_CARDS).expect("missing Agent Skills exports");
    assert_eq!(
        digest(&source),
        SKILL_CARDS_PIN,
        "Agent Skills exports changed"
    );
    let skills: Vec<_> = source
        .lines()
        .map(|line| parse(line).expect("invalid Agent Skills card"))
        .collect();
    compile(
        "agent_skills",
        &skills,
        SKILL_RULES,
        SKILL_RULE_PIN,
        SKILL_CATALOG_PIN,
    );
}
