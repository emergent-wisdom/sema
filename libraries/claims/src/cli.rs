use crate::{Library, Manifest, Result, MANIFEST};
use serde_json::{json, Value};
use std::io::{self, Read};

pub const HELP: &str = r#"Sema Claims · read-only typed observations
  sema --library claims demo
  sema --library claims stats
  sema --library claims list
  sema --library claims for WORD
  sema --library claims lookup CLAIM
  sema --library claims review CLAIM
  sema --library claims check '{"claim":"NoExternalWrites","inputs":{"n_external_writes":0}}'
  sema --library claims replay '{"definition":"...","claim":"...","binding":"...","inputs":{}}'

Use - for a JSON request on stdin. The standalone sema-claims binary takes
the same commands. Copy all three IDs from one link returned by "for".
A result concerns only the stated claim on the supplied values.
Confirm evidence, other clauses and authority separately."#;

fn review(library: &Library, reference: &str) -> Result<Value> {
    let rule = &library.claim(reference)?.rule;
    for line in include_str!("../reviews.jsonl").lines() {
        let mut item: Value = serde_json::from_str(line).map_err(|e| e.to_string())?;
        if item["claim"] == rule.id {
            item["scope"] = json!(rule.scope);
            return Ok(item);
        }
    }
    Err("Missing claim review".to_string())
}

fn demo(library: &Library) -> Result<Value> {
    let mut results = Vec::new();
    for (name, inputs) in [
        (
            "ControlCostIncreased",
            json!({"ongoing":true,"same_objective":true,"same_control":true,"cost_before":4,"cost_after":7}),
        ),
        (
            "ControlCapacityDeclined",
            json!({"ongoing":true,"same_objective":true,"same_control":true,"capacity_before":10,"capacity_after":10}),
        ),
        (
            "RollbackSlower",
            json!({"same_target":true,"before_ms":1500}),
        ),
    ] {
        let rule = library.claim(name)?;
        let link = library
            .links()
            .find(|l| l.definition.starts_with("sema:Brakefade#") && l.claim == rule.rule.id)
            .ok_or("Missing demo link")?;
        let request = json!({"definition":link.definition,"claim":link.claim,"binding":link.binding,"inputs":inputs});
        let answer = library.check(&request.to_string(), true)?;
        results.push(json!({"name":name,"request":request,"result":answer}));
    }
    Ok(json!({"word":"Brakefade","results":results,
      "reading":"The same control costs more. Its measured capacity is unchanged. Rollback time remains unknown. Review comparability and other controls independently."}))
}

pub fn run(args: Vec<String>) -> Result<()> {
    let (cmd, tail) = args
        .split_first()
        .map(|(a, t)| (a.as_str(), t))
        .unwrap_or(("help", &[]));
    if matches!(cmd, "--help" | "-h" | "help") && tail.is_empty() {
        println!("{HELP}");
        return Ok(());
    }
    let catalog = Library::bundled()?;
    let result = match (cmd, tail) {
        ("stats", []) => {
            json!({"counts":catalog.stats(),"edition":serde_json::from_str::<Manifest>(MANIFEST).map_err(|e|e.to_string())?})
        }
        ("list", []) => json!(catalog.claims().map(|c| &c.rule.name).collect::<Vec<_>>()),
        ("demo", []) => demo(&catalog)?,
        ("for", [name]) => catalog.for_word(name)?,
        ("lookup", [name]) => catalog.lookup(name)?,
        ("review", [name]) => review(&catalog, name)?,
        ("check" | "replay", [arg]) => {
            let mut input = String::new();
            if arg == "-" {
                io::stdin()
                    .lock()
                    .take(65537)
                    .read_to_string(&mut input)
                    .map_err(|e| e.to_string())?;
            } else {
                input.push_str(arg)
            }
            catalog.check(&input, cmd == "replay")?
        }
        ("trees", []) => {
            for c in catalog.claims() {
                println!("{}", json!({"claim":c.rule.id,"program":c.program}));
            }
            return Ok(());
        }
        _ => {
            return Err(
                "Expected a Claims command and its arguments. See --library claims help.".into(),
            )
        }
    };
    println!("{result}");
    Ok(())
}
