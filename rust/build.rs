//! Compile the reviewed, pinned Rattle expression subset into native functions.
//! Only repository inputs participate. The installed runtime never compiles
//! code from a peer, a workspace, an environment variable or an external file.
#[path = "src/json.rs"]
mod json;

use json::{parse, quote, Value};
use sha2::{Digest, Sha256};
use std::fmt::Write;
use std::path::Path;
use std::{env, fs};

const RULES: &str = "../verification/rattle/variants.jsonl";
const CARDS: &str = "../data/vocabulary";
// Updating these pins requires reviewing the source and replaying verification.
const RULE_PIN: &str = "1ae6feb7b84c2d58029206a8e2f5a62c1f23aeb35802548c0f2c5dfd0f7125fb";
const CATALOG_PIN: &str = "dedfe3959564865a107662dc5784ddb024e99650fc3d47bfd79ab2a31a7b87a1";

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
            .all(|c| c.is_ascii_alphanumeric() || b" _!&|()+<=>".contains(&c)),
        "unexpected expression in {name}"
    );
    writeln!(functions, "{sig} {{ {body} }}").unwrap();
    writeln!(cases, "{id} => {name}({}),", args.join(", ")).unwrap();
}

fn main() {
    println!("cargo:rerun-if-changed={CARDS}");
    println!("cargo:rerun-if-changed={RULES}");
    println!("cargo:rerun-if-changed=src/json.rs");
    let variants = fs::read_to_string(RULES).expect("missing Rattle rules");
    assert_eq!(digest(&variants), RULE_PIN, "Rattle rule set changed");
    let mut catalog = String::new();
    let mut functions = String::new();
    let mut cases = String::new();
    let mut exports = fs::read_dir(CARDS)
        .expect("missing Bootstrap exports")
        .map(|entry| entry.unwrap().path())
        .filter(|p| p.extension().is_some_and(|s| s == "json"))
        .collect::<Vec<_>>();
    exports.sort();
    let count = exports.len();
    assert_eq!(
        count,
        variants.lines().count(),
        "Every Bootstrap card needs a corresponding verified rule"
    );
    for (i, (path, line)) in exports.iter().zip(variants.lines()).enumerate() {
        let row = parse(line).expect("invalid variant");
        let handle = text(&row, "handle");
        assert_eq!(
            path.file_stem().unwrap(),
            handle,
            "Unexpected export for {handle}"
        );
        let card = parse(&fs::read_to_string(path).unwrap()).expect("invalid Bootstrap card");
        let rule = row.get("variant").expect("missing variant");
        assert_eq!(text(&card, "handle"), handle);
        assert_eq!(
            text(&card, "sema_id"),
            text(rule, "ref"),
            "stale rule for {handle}"
        );
        let hash = digest(&rule.encode());
        assert_eq!(
            hash,
            text(&row, "variant_sha256"),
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
        CATALOG_PIN,
        "Catalog differs from the verified edition"
    );
    let out = env::var_os("OUT_DIR").unwrap();
    let output = Path::new(&out);
    writeln!(
        functions,
        "pub const COUNT: usize = {count};\npub const DIGEST: &str = {CATALOG_PIN:?};"
    )
    .unwrap();
    writeln!(functions,"pub fn run(id: usize, a: &[u32]) -> bool {{ match id {{ {cases} _ => unreachable!(\"invalid card index\") }} }}").unwrap();
    fs::write(output.join("catalog.jsonl"), catalog).unwrap();
    fs::write(output.join("predicates.rs"), functions).unwrap();
}
