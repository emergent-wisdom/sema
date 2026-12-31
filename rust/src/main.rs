#![forbid(unsafe_code)]
mod demo;

use sema_claims::say;
use sema_native::{Library, Sema};
use std::io::{self, BufRead, Read, Write};
use std::path::Path;
use std::process::ExitCode;

const HELP: &str = r#"Sema · native agent runtime

Usage    sema [--workspace DIR | --library agent-skills | --library claims] COMMAND [JSON | REFERENCE]

  --library agent-skills  Select the read-only Agent Skills rules and cards
  --library claims        Run the read-only Claims commands (try demo or help)

  demo                  Check a received definition against the agreed ID
  demo library          Check all of Bootstrap with two offline agents
  demo fourth-clamp     Replay a ship's claim and signed sensor readings
  demo fourth-clamp --rattle PATH
                        Pair Rust with a trusted local sema-rattle launcher
  mcp                   Serve agent tools over stdio (one JSON-RPC message per line)
  mcp --with-claims     Also offer the tools that list and replay Claims
  stats | root          Show the vocabulary or its content identities
  search TEXT           Find words by situation, mechanism or name
                        Check how each mechanism fits. None may apply.
  lookup REF            Read a card
  variant REF           Inspect its rule, input schema and verification scope
  coverage REF | JSON   Inspect clauses and dependencies (depth defaults to 0)
  claims REF            Find claims linked to a Bootstrap word
  replay_claim JSON     Recheck a pinned claim on supplied values
  check JSON            Evaluate the rule on typed observations
  payload JSON          Validate an instance against the card's data schema
  handshake JSON        Compare a definition and optionally its executable rule
  propose_context JSON  Prepare a shared vocabulary
  verify_context JSON   Verify a peer's proposal
  coordinate JSON       Check a full agreed batch
  create_claim JSON     Bundle a count with signed EffectBarrier readings
  verify_claim JSON     Verify a peer packet and independently recount
  tally JSON            Replay a binary poll (Bootstrap only)
  resolve | tree | graph_skeleton | use | validate | mint | reset_session

Examples
  sema demo
  sema demo library
  sema demo fourth-clamp
  sema --library claims for Brakefade
  sema --library claims demo
  sema --library agent-skills demo
  sema --library agent-skills variant BehaviorTestSlices
  sema variant Quorum
  sema coverage Think
  sema coverage '{"ref":"Vote","depth":1}'
  sema check '{"ref":"Quorum","inputs":{"n_members":5,"n_initial_k":3,"n_current_k":3,"n_participants":3}}'

PASS applies only to the named predicates on supplied observations.
Review the evidence, remaining clauses and dependency checks separately.
Only signed sensor tools require trusted local policy JSON in SEMA_EVIDENCE_POLICY.
Claims replay does not verify signatures, dependencies or authority.
create_claim, verify_claim and replay_claim read JSON from stdin when given -.
Never accept peer-supplied policy.

Use an existing private directory for optional local storage. Without it, new
cards live in memory for one session. Set SEMA_DISABLE_MINT=true for read-only use."#;

const MAX_LINE: u64 = 8 * 1024 * 1024;

fn serve(mut runtime: Sema) -> io::Result<()> {
    // Limit untrusted single-line messages while accepting full-library batches.
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let mut line = Vec::new();
    loop {
        line.clear();
        let size = (&mut input)
            .take(MAX_LINE + 1)
            .read_until(b'\n', &mut line)?;
        if size == 0 {
            return Ok(());
        }
        if size as u64 > MAX_LINE {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "MCP request exceeds 8 MiB",
            ));
        }
        // Text that is not UTF-8 is not JSON either. It gets the same parse error.
        let text = std::str::from_utf8(&line).unwrap_or("not UTF-8");
        if let Some(reply) = runtime.rpc(text) {
            writeln!(output, "{reply}")?;
            output.flush()?;
        }
    }
}

fn run() -> Result<(), String> {
    let mut args = std::env::args().skip(1).peekable();
    let library = if args.peek().is_some_and(|s| s == "--library") {
        args.next();
        match args.next().as_deref() {
            Some("claims") => return sema_claims::cli::run(args.collect()),
            Some("agent-skills") => Library::AgentSkills,
            _ => return Err("Expected --library agent-skills or --library claims".into()),
        }
    } else {
        Library::Bootstrap
    };
    let directory =
        if library == Library::Bootstrap && args.peek().is_some_and(|s| s == "--workspace") {
            args.next();
            Some(args.next().ok_or("Expected --workspace DIR")?)
        } else {
            None
        };
    let command = args.next().unwrap_or_else(|| "--help".into());
    let arg = args.next();
    let clamp = command == "demo" && arg.as_deref() == Some("fourth-clamp");
    let full = command == "demo" && arg.as_deref() == Some("library");
    let claims_tools = command == "mcp" && arg.as_deref() == Some("--with-claims");
    let partner = if clamp && args.peek().is_some_and(|s| s == "--rattle") {
        args.next();
        Some(
            args.next()
                .filter(|s| !s.is_empty())
                .ok_or("Expected --rattle PATH")?,
        )
    } else {
        None
    };
    if args.next().is_some() {
        return Err("Expected one JSON argument. See sema --help.".into());
    }
    if arg.is_some()
        && !(clamp || full || claims_tools)
        && matches!(command.as_str(), "demo" | "mcp")
    {
        return Err(format!("Unexpected argument for {command}"));
    }
    match command.as_str() {
        "help" | "--help" | "-h" => {
            say!("{HELP}");
            return Ok(());
        }
        "version" | "--version" | "-V" => {
            say!("sema-native {}", env!("CARGO_PKG_VERSION"));
            return Ok(());
        }
        "demo" if directory.is_some() => {
            return Err("The demo uses isolated sessions. Omit --workspace.".into())
        }
        "demo" if clamp && library != Library::Bootstrap => {
            return Err("The Fourth Clamp requires Bootstrap".into())
        }
        "demo" if clamp => {
            return match partner {
                Some(path) => demo::fourth_clamp_mixed(Path::new(&path)),
                None => demo::fourth_clamp(),
            }
        }
        "demo" if full && library != Library::Bootstrap => {
            return Err("Omit library to check all of Agent Skills".into())
        }
        "demo" if full || library != Library::Bootstrap => return demo::run(library),
        "demo" => return demo::definition(),
        _ => {}
    }
    if command.starts_with("--") {
        return Err("Unexpected option. See sema --help.".into());
    }
    let mut runtime = match library {
        Library::Bootstrap => Sema::open(directory.as_deref().map(Path::new))?,
        Library::AgentSkills => Sema::agent_skills()?,
    };
    let name = command.strip_prefix("sema_").unwrap_or(&command);
    if library == Library::Bootstrap
        && (command == "mcp" || matches!(name, "create_claim" | "verify_claim"))
    {
        if let Some(policy) = std::env::var_os("SEMA_EVIDENCE_POLICY") {
            runtime =
                runtime.with_evidence_policy(policy.to_str().ok_or("Expected UTF-8 policy")?)?;
        }
    }
    if claims_tools {
        runtime = runtime.with_claims_tools()?;
    }
    if command == "mcp" {
        return serve(runtime).map_err(|e| e.to_string());
    }
    let params = match arg {
        None => "{}".to_owned(),
        Some(s) if s == "-" && matches!(name, "create_claim" | "verify_claim" | "replay_claim") => {
            let mut input = String::new();
            io::stdin()
                .take(MAX_LINE + 1)
                .read_to_string(&mut input)
                .map_err(|e| e.to_string())?;
            if input.len() as u64 > MAX_LINE {
                return Err("Claim request exceeds 8 MiB".into());
            }
            input
        }
        Some(s) if s.trim_start().starts_with('{') => s,
        Some(s) if name == "search" => serde_json::json!({"query":s}).to_string(),
        Some(s) => serde_json::json!({"ref":s}).to_string(),
    };
    let result = runtime.call(&format!("sema_{name}"), &params)?;
    say!("{result}");
    Ok(())
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("sema: {err}");
            ExitCode::FAILURE
        }
    }
}
