#![forbid(unsafe_code)]
mod demo;

use sema_native::Sema;
use std::io::{self, BufRead, Read, Write};
use std::path::Path;
use std::process::ExitCode;

const HELP: &str = r#"Sema · native agent runtime

Usage    sema [--workspace DIR | --library agent-skills] COMMAND [JSON | REFERENCE]

  --library agent-skills  Select 184 read-only skills with their own identities

  demo                  Run the offline two-agent demo on all 617 Bootstrap cards
  mcp                   Serve agent tools over stdio (one JSON-RPC message per line)
  stats | root          Show the vocabulary or its content identities
  search TEXT           Search by keywords
  lookup REF            Read a card
  variant REF           Inspect its rule, input schema and verification scope
  check JSON            Evaluate the rule on typed observations
  payload JSON          Validate an instance against the card's data schema
  handshake JSON        Compare a definition and optionally its executable rule
  propose_context JSON  Prepare a shared vocabulary
  verify_context JSON   Verify a peer's proposal
  coordinate JSON       Check a full agreed batch
  tally JSON            Replay a binary poll
  resolve | tree | graph_skeleton | use | validate | mint | reset_session

Examples
  sema demo
  sema --library agent-skills lookup BehaviorTestSlices
  sema variant Quorum
  sema check '{"ref":"Quorum","inputs":{"n_members":5,"n_initial_k":3,"n_current_k":3,"n_participants":3}}'

Use an existing private directory for optional local storage. Without it, new
cards live in memory for one session. Set SEMA_DISABLE_MINT=true for read-only use."#;

fn serve(mut runtime: Sema) -> io::Result<()> {
    // Limit untrusted single-line messages while accepting 617-card batches.
    const MAX_LINE: u64 = 8 * 1024 * 1024;
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let mut line = String::new();
    loop {
        line.clear();
        let size = (&mut input).take(MAX_LINE + 1).read_line(&mut line)?;
        if size == 0 {
            return Ok(());
        }
        if size as u64 > MAX_LINE {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "MCP request exceeds 8 MiB",
            ));
        }
        if let Some(reply) = runtime.rpc(&line) {
            writeln!(output, "{reply}")?;
            output.flush()?;
        }
    }
}

fn run() -> Result<(), String> {
    let mut args = std::env::args().skip(1).peekable();
    let skills = args.peek().is_some_and(|s| s == "--library");
    if skills {
        args.next();
        if args.next().as_deref() != Some("agent-skills") {
            return Err("Expected --library agent-skills".into());
        }
    }
    let directory = if !skills && args.peek().is_some_and(|s| s == "--workspace") {
        args.next();
        Some(args.next().ok_or("Expected --workspace DIR")?)
    } else {
        None
    };
    let command = args.next().unwrap_or_else(|| "--help".into());
    let arg = args.next();
    if args.next().is_some() {
        return Err("Expected one JSON argument. See sema --help.".into());
    }
    if arg.is_some() && matches!(command.as_str(), "demo" | "mcp") {
        return Err(format!("Unexpected argument for {command}"));
    }
    match command.as_str() {
        "help" | "--help" | "-h" => {
            println!("{HELP}");
            return Ok(());
        }
        "version" | "--version" | "-V" => {
            println!("sema-native {}", env!("CARGO_PKG_VERSION"));
            return Ok(());
        }
        "demo" if directory.is_some() || skills => {
            return Err(
                "The demo uses isolated Bootstrap sessions. Omit --workspace and --library.".into(),
            )
        }
        "demo" => return demo::run(),
        _ => {}
    }
    if command.starts_with("--") {
        return Err("Unexpected option. See sema --help.".into());
    }
    let mut runtime = if skills {
        Sema::agent_skills()?
    } else {
        Sema::open(directory.as_deref().map(Path::new))?
    };
    if command == "mcp" {
        return serve(runtime).map_err(|e| e.to_string());
    }
    let name = command.strip_prefix("sema_").unwrap_or(&command);
    let params = match arg {
        None => "{}".to_owned(),
        Some(s) if s.trim_start().starts_with('{') => s,
        Some(s) if name == "search" => serde_json::json!({"query":s}).to_string(),
        Some(s) => serde_json::json!({"ref":s}).to_string(),
    };
    let result = runtime.call(&format!("sema_{name}"), &params)?;
    println!("{result}");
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
