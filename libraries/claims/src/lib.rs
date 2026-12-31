//! Typed claims evaluate observations. A separate index relates them to words.
//! Never treat a successful evaluation as evidence of provenance or permission.
#![forbid(unsafe_code)]

pub mod cli;
pub mod decision;
pub mod language;

use decision::Inputs;
use language::{compile, Program};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};

pub type Result<T> = std::result::Result<T, String>;
fn require(ok: bool, message: &str) -> Result<()> {
    ok.then_some(()).ok_or_else(|| message.to_string())
}

pub const CLAIMS: &str = include_str!("../claims.jsonl");
pub const LINKS: &str = include_str!("../bootstrap.jsonl");
pub const MANIFEST: &str = include_str!("../manifest.json");

/// Write one line to standard output. A reader such as `head` may stop early.
/// That ends the program quietly. Any other failure is reported.
pub fn say(line: std::fmt::Arguments) {
    use std::io::{stdout, ErrorKind, Write};
    if let Err(error) = writeln!(stdout(), "{line}") {
        if error.kind() == ErrorKind::BrokenPipe {
            std::process::exit(0);
        }
        eprintln!("Cannot write the output: {error}");
        std::process::exit(1);
    }
}

/// `println!` without its panic when the reader is gone.
#[macro_export]
macro_rules! say {
    () => { $crate::say(format_args!("")) };
    ($($text:tt)*) => { $crate::say(format_args!($($text)*)) };
}

fn parse<'a, T: Deserialize<'a>>(s: &'a str) -> Result<T> {
    serde_json::from_str(s).map_err(|e| e.to_string())
}

// Only absence denotes a local default. Null, malformed or empty pins must fail.
fn pin<'de, D: serde::Deserializer<'de>>(d: D) -> std::result::Result<String, D::Error> {
    let value = String::deserialize(d)?;
    if value.is_empty() {
        return Err(serde::de::Error::custom("Empty identity"));
    }
    Ok(value)
}

fn digest(data: &str) -> String {
    format!("{:x}", Sha256::digest(data.as_bytes()))
}

/// Tuple boundaries are explicit. A word ID, release version, mapping or
/// optional verifier implementation is never an input to a claim's digest.
pub fn claim_id(name: &str, kind: &str, scope: &str, source: &str) -> String {
    let mut sha = Sha256::new();
    sha.update(b"sema-claim-v1\0");
    for item in [kind, scope, source] {
        sha.update((item.len() as u64).to_be_bytes());
        sha.update(item.as_bytes());
    }
    format!("claim:{name}#mh:SHA-256:{:x}", sha.finalize())
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Rule {
    pub name: String,
    pub id: String,
    pub kind: String,
    pub scope: String,
    pub program: String,
}

pub struct Claim {
    pub rule: Rule,
    pub program: Program,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Link {
    pub definition: String,
    pub claim: String,
    pub checked: Vec<String>,
    pub partial: Vec<String>,
    pub unchecked: Vec<String>,
    pub boundary: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub variant_sha256: Option<String>,
    #[serde(skip_deserializing)]
    pub binding: String,
}

fn is_hash(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))
}

fn word_name(s: &str) -> Result<&str> {
    let (name, hash) = s
        .strip_prefix("sema:")
        .and_then(|r| r.split_once("#mh:SHA-256:"))
        .ok_or("Expected full Sema definition ID")?;
    require(
        name.starts_with(|c: char| c.is_ascii_alphabetic())
            && name
                .bytes()
                .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'-' | b'_'))
            && is_hash(hash),
        "Invalid Sema definition ID",
    )?;
    Ok(name)
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Manifest {
    pub schema: String,
    pub version: String,
    pub claims_sha256: String,
    pub mapping_version: String,
    pub mapping_sha256: String,
    pub canonicalization: u32,
}

pub struct Library {
    claims: BTreeMap<String, Claim>,
    words: BTreeMap<String, String>,
    links: Vec<Link>,
}

impl Library {
    pub fn bundled() -> Result<Self> {
        let m: Manifest = parse(MANIFEST)?;
        require(
            m.schema == "sema-claims-v1"
                && m.canonicalization == 3
                && m.claims_sha256 == digest(CLAIMS)
                && m.mapping_sha256 == digest(LINKS),
            "Wrong edition or damaged Claims library",
        )?;
        Self::load(CLAIMS, LINKS)
    }

    /// Trusted local source files. Pass an empty mapping for a standalone library.
    pub fn load(rules: &str, mapping: &str) -> Result<Self> {
        let mut claims = BTreeMap::new();
        let mut ids = BTreeSet::new();
        for line in rules.lines() {
            let rule: Rule = parse(line)?;
            require(
                matches!(rule.kind.as_str(), "mechanical" | "assisted" | "judgment")
                    && !rule.scope.trim().is_empty(),
                "Invalid kind or empty claim scope",
            )?;
            let program = compile(&rule.program).map_err(|e| format!("{}: {e}", rule.name))?;
            require(
                rule.id == claim_id(&rule.name, &rule.kind, &rule.scope, &rule.program)
                    && rule.name.starts_with(|c: char| c.is_ascii_alphabetic())
                    && rule
                        .name
                        .bytes()
                        .all(|c| c.is_ascii_alphanumeric() || c == b'_')
                    && rule.name.len() <= 80,
                "Invalid claim identity",
            )?;
            require(
                ids.insert(rule.id.clone())
                    && claims
                        .insert(rule.name.clone(), Claim { rule, program })
                        .is_none(),
                "Duplicate claim",
            )?;
        }
        let mut words = BTreeMap::new();
        let mut links = Vec::new();
        let mut pairs = BTreeSet::new();
        for line in mapping.lines() {
            let mut link: Link = parse(line)?;
            let name = word_name(&link.definition)?.to_owned();
            let current = words.entry(name).or_insert_with(|| link.definition.clone());
            require(
                *current == link.definition,
                "Conflicting definition versions",
            )?;
            require(ids.contains(&link.claim), "Unknown or stale claim ID")?;
            require(
                pairs.insert((link.definition.clone(), link.claim.clone())),
                "Duplicate binding",
            )?;
            require(
                !link.boundary.trim().is_empty()
                    && link.variant_sha256.as_deref().is_none_or(is_hash),
                "Invalid review",
            )?;
            let mut paths = BTreeSet::new();
            for p in link
                .checked
                .iter()
                .chain(&link.partial)
                .chain(&link.unchecked)
            {
                require(
                    p.starts_with('/') && paths.insert(p),
                    "Invalid or overlapping review paths",
                )?;
            }
            require(
                !link.checked.is_empty() || !link.partial.is_empty(),
                "Empty review",
            )?;
            // Only the affected pair needs new agreement when a review changes.
            link.binding = format!("link:sha256:{}", digest(&format!("sema-link-v1\0{line}")));
            links.push(link);
        }
        Ok(Self {
            claims,
            words,
            links,
        })
    }

    pub fn claims(&self) -> impl Iterator<Item = &Claim> {
        self.claims.values()
    }
    pub fn links(&self) -> impl Iterator<Item = &Link> {
        self.links.iter()
    }
    pub fn stats(&self) -> Value {
        json!({"claims":self.claims.len(),"mapped_words":self.words.len(),"bindings":self.links.len()})
    }
    pub fn claim(&self, reference: &str) -> Result<&Claim> {
        let key = reference
            .strip_prefix("claim:")
            .and_then(|r| r.split_once('#'))
            .map(|(h, _)| h)
            .unwrap_or(reference);
        let c = self.claims.get(key).ok_or("Unknown claim")?;
        require(
            c.rule.id == reference || c.rule.name == reference,
            "Stale claim ID",
        )?;
        Ok(c)
    }
    pub fn lookup(&self, reference: &str) -> Result<Value> {
        let c = self.claim(reference)?;
        let links: Vec<_> = self.links.iter().filter(|l| l.claim == c.rule.id).collect();
        Ok(
            json!({"rule":c.rule,"inputs":c.program.inputs,"bindings":links,"result_scope":"claim_only"}),
        )
    }
    /// A reference can have the right name and another ID. Name the current one.
    fn current(&self, reference: &str) -> Result<()> {
        let id = word_name(reference).ok().and_then(|n| self.words.get(n));
        match id {
            Some(id) if id != reference => Err(format!(
                "The claims are for {id}. Your reference has another ID."
            )),
            _ => Ok(()),
        }
    }
    pub fn for_word(&self, reference: &str) -> Result<Value> {
        let name = if reference.starts_with("sema:") {
            word_name(reference)?
        } else {
            reference
        };
        let id = self
            .words
            .get(name)
            .ok_or("No mapped word with this name")?;
        self.current(reference)?;
        let mut rows = Vec::new();
        for l in self.links.iter().filter(|l| &l.definition == id) {
            let claim = self.claim(&l.claim)?;
            rows.push(
                json!({"name":claim.rule.name,"scope":claim.rule.scope,"kind":claim.rule.kind,
                "inputs":claim.program.inputs,"link":l}),
            );
        }
        Ok(
            json!({"definition":id,"claims":rows,"definition_verification":"incomplete",
            "dependencies_evaluated":false}),
        )
    }
    /// A peer request must pin the claim, definition and individual mapping.
    /// A local query may refer to a standalone claim by its short name.
    pub fn check(&self, text: &str, peer: bool) -> Result<Value> {
        #[derive(Deserialize)]
        #[serde(deny_unknown_fields)]
        struct Query {
            claim: String,
            inputs: Inputs,
            #[serde(default, deserialize_with = "pin")]
            definition: String,
            #[serde(default, deserialize_with = "pin")]
            binding: String,
        }
        require(text.len() <= 65536, "Claim request exceeds 64 KiB")?;
        let q: Query = parse(text)?;
        let c = self.claim(&q.claim)?;
        let link = if peer || !q.binding.is_empty() || !q.definition.is_empty() {
            require(
                q.claim == c.rule.id,
                "A bound claim needs the complete claim ID",
            )?;
            self.current(&q.definition)?;
            Some(
                self.links
                    .iter()
                    .find(|l| {
                        l.claim == q.claim && l.definition == q.definition && l.binding == q.binding
                    })
                    .ok_or("Unknown, stale or mismatched claim binding")?,
            )
        } else {
            None
        };
        let (answer, missing) = c.program.evaluate(&q.inputs)?;
        let state = match answer {
            Some(true) => "supported",
            Some(false) => "contradicted",
            None => "unresolved",
        };
        Ok(
            json!({"claim":c.rule.id,"kind":c.rule.kind,"scope":c.rule.scope,"state":state,
            "predicate_result":answer,"missing":missing,"result_scope":"claim_only",
            "link":link,"binding_checked":link.is_some(),"definition_verification":"incomplete",
            "inputs_authenticated":false,"dependencies_evaluated":false,"action_authorized":false}),
        )
    }
}
