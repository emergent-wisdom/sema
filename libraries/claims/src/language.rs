//! Small typed dataflow language. One output, no authority or executable actions.
use crate::{require, Result};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "lowercase")]
pub(crate) enum Term {
    Slot { i: usize },
    Lit { v: u32 },
    Plus { x: Box<Term>, y: Box<Term> },
    Minus { x: Box<Term>, y: Box<Term> },
    Times { x: Box<Term>, y: Box<Term> },
}
#[derive(Debug, Clone, Serialize)]
#[serde(rename_all = "lowercase")]
pub(crate) enum Formula {
    Flag { i: usize },
    Eq { x: Term, y: Term },
    Lt { x: Term, y: Term },
    Le { x: Term, y: Term },
    Neg { x: Box<Formula> },
    Both { x: Box<Formula>, y: Box<Formula> },
    Either { x: Box<Formula>, y: Box<Formula> },
}
#[derive(Debug, Clone, Copy, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Type {
    Bool,
    U32,
}
#[derive(Debug, Serialize)]
pub struct Input {
    pub name: String,
    pub ty: Type,
}
#[derive(Debug, Serialize)]
pub struct Program {
    pub name: String,
    pub inputs: Vec<Input>,
    pub(crate) root: Formula,
}

enum Node {
    Number(Term, u128),
    Truth(Formula),
}
struct Entry {
    node: Node,
    cost: usize,
    depth: usize,
}
impl Entry {
    fn truth(&self) -> Result<Formula> {
        match &self.node {
            Node::Truth(f) => Ok(f.clone()),
            _ => Err("expected a truth value".into()),
        }
    }
    fn number(&self) -> Result<(Term, u128)> {
        match &self.node {
            Node::Number(n, m) => Ok((n.clone(), *m)),
            _ => Err("expected a number".into()),
        }
    }
}
const KEYWORDS: &[&str] = &[
    "claims", "preview", "input", "bool", "u32", "test", "let", "claim", "not", "all", "any",
    "report",
];
fn name(x: &str) -> Result<()> {
    require(
        x.len() <= 64
            && x.starts_with(|c: char| c.is_ascii_alphabetic())
            && x.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
            && !KEYWORDS.contains(&x),
        "invalid name",
    )
}

#[derive(Default)]
struct Parser {
    terms: BTreeMap<String, Entry>,
    unused: BTreeSet<String>,
    inputs: Vec<Input>,
    sealed: Option<String>,
}
impl Parser {
    fn store(&mut self, label: &str, node: Node, cost: usize, depth: usize) -> Result<()> {
        name(label)?;
        require(
            self.terms.len() < 128 && self.inputs.len() <= 32,
            "too many declarations",
        )?;
        require(!self.terms.contains_key(label), "duplicate name")?;
        require(
            depth <= 48 && cost <= 4096,
            "expression exceeds expansion limit",
        )?;
        self.terms.insert(label.into(), Entry { node, cost, depth });
        self.unused.insert(label.into());
        Ok(())
    }
    fn fetch(&mut self, k: &str) -> Result<&Entry> {
        self.unused.remove(k);
        self.terms.get(k).ok_or_else(|| format!("unknown name {k}"))
    }
    fn numeric(&mut self, k: &str) -> Result<(Term, u128, usize, usize)> {
        if k.starts_with(|c: char| c.is_ascii_digit()) {
            let v = k.parse::<u32>().map_err(|_| "integer out of range")?;
            require(v.to_string() == k, "noncanonical integer")?;
            Ok((Term::Lit { v }, u128::from(v), 1, 0))
        } else {
            let e = self.fetch(k)?;
            let (t, m) = e.number()?;
            Ok((t, m, e.cost, e.depth))
        }
    }
    fn line(&mut self, line: &[&str]) -> Result<()> {
        require(self.sealed.is_none(), "report must be last")?;
        match line {
            ["input", k, kind] => {
                require(
                    self.terms.len() == self.inputs.len(),
                    "declare all inputs before use",
                )?;
                let i = self.inputs.len();
                let (ty, item) = match *kind {
                    "bool" => (Type::Bool, Node::Truth(Formula::Flag { i })),
                    "u32" => (
                        Type::U32,
                        Node::Number(Term::Slot { i }, u128::from(u32::MAX)),
                    ),
                    _ => return Err("only u32 or bool inputs are allowed".into()),
                };
                self.inputs.push(Input {
                    name: k.to_string(),
                    ty,
                });
                self.store(k, item, 1, 0)
            }
            [kind @ ("test" | "let"), k, "=", a, op, b] => {
                let (x, m, c1, d1) = self.numeric(a)?;
                let (y, n, c2, d2) = self.numeric(b)?;
                let item = match (*kind, *op) {
                    ("test", "==") => Node::Truth(Formula::Eq { x, y }),
                    ("test", "!=") => Node::Truth(Formula::Neg {
                        x: Box::new(Formula::Eq { x, y }),
                    }),
                    ("test", "<") => Node::Truth(Formula::Lt { x, y }),
                    ("test", ">") => Node::Truth(Formula::Lt { x: y, y: x }),
                    ("test", "<=") => Node::Truth(Formula::Le { x, y }),
                    ("test", ">=") => Node::Truth(Formula::Le { x: y, y: x }),
                    ("let", "+") => Node::Number(
                        Term::Plus {
                            x: Box::new(x),
                            y: Box::new(y),
                        },
                        m.checked_add(n).ok_or("sum could overflow")?,
                    ),
                    ("let", "-") => Node::Number(
                        Term::Minus {
                            x: Box::new(x),
                            y: Box::new(y),
                        },
                        m,
                    ),
                    ("let", "*") => Node::Number(
                        Term::Times {
                            x: Box::new(x),
                            y: Box::new(y),
                        },
                        m.checked_mul(n).ok_or("product could overflow")?,
                    ),
                    _ => return Err("unsupported numeric operator".into()),
                };
                let delta = if *op == "!=" { 2 } else { 1 };
                self.store(k, item, c1 + c2 + delta, d1.max(d2) + delta)
            }
            ["claim", k, "=", "not", arg] => {
                let e = self.fetch(arg)?;
                let (x, c, d) = (e.truth()?, e.cost, e.depth);
                self.store(
                    k,
                    Node::Truth(Formula::Neg { x: Box::new(x) }),
                    c + 1,
                    d + 1,
                )
            }
            ["claim", k, "=", op @ ("all" | "any"), tail @ ..] if tail.len() >= 2 => {
                require(tail.len() <= 64, "too many branches")?;
                let mut args = tail.iter().rev();
                let e = self.fetch(args.next().ok_or("empty gate")?)?;
                let (mut value, mut cost, mut depth) = (e.truth()?, e.cost, e.depth);
                for arg in args {
                    let child = self.fetch(arg)?;
                    cost += 1 + child.cost;
                    depth = depth.max(child.depth) + 1;
                    require(cost <= 4096 && depth <= 48, "gate exceeds expansion limit")?;
                    let (x, y) = (Box::new(child.truth()?), Box::new(value));
                    value = if *op == "all" {
                        Formula::Both { x, y }
                    } else {
                        Formula::Either { x, y }
                    };
                }
                self.store(k, Node::Truth(value), cost, depth)
            }
            ["report", out] => {
                require(
                    !self.inputs.is_empty() && self.unused.len() == 1 && self.unused.contains(*out),
                    "report needs one complete root, with no dangling definitions",
                )?;
                self.sealed = Some(out.to_string());
                Ok(())
            }
            _ => Err("expected an input, let, test, claim or report".into()),
        }
    }
}
pub fn compile(src: &str) -> Result<Program> {
    require(
        src.len() <= 32768 && src.bytes().all(|x| matches!(x, 9 | 10 | 13 | 32..=126)),
        "expected ASCII of at most 32 KiB",
    )?;
    let mut parser = Parser::default();
    let mut header = false;
    for (i, line) in src.lines().enumerate() {
        let words: Vec<_> = line.split_ascii_whitespace().collect();
        if words.is_empty() {
            continue;
        }
        if !header {
            require(words == ["claims", "preview"], "expected claims preview")?;
            header = true;
        } else {
            parser
                .line(&words)
                .map_err(|e| format!("line {}: {e}", i + 1))?;
        }
    }
    let label = parser.sealed.ok_or("missing report")?;
    let root = parser.terms[&label].truth()?;
    Ok(Program {
        name: label,
        inputs: parser.inputs,
        root,
    })
}
