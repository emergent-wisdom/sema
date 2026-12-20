//! A local client for two independent copies of this executable's MCP server.
use sema_native::Library;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::io::{BufRead, BufReader, Write};
use std::process::{Child, ChildStdout, Command, Stdio};

const VERSION: &str = "2025-11-25";

struct Peer {
    child: Child,
    output: BufReader<ChildStdout>,
    id: u32,
}

impl Drop for Peer {
    fn drop(&mut self) {
        // Reap the child even when a failed assertion or RPC ends the demo early.
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

impl Peer {
    fn start(name: &str, library: Library) -> Result<Self, String> {
        let exe = std::env::current_exe().map_err(|e| e.to_string())?;
        let mut command = Command::new(exe);
        if library == Library::AgentSkills {
            command.args(["--library", library.name()]);
        }
        let mut child = command
            .arg("mcp")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .map_err(|e| format!("Cannot start {name}: {e}"))?;
        let output = BufReader::new(child.stdout.take().expect("piped stdout"));
        let mut peer = Self {
            child,
            output,
            id: 0,
        };
        let init = peer.rpc(
            "initialize",
            json!({
                "protocolVersion": VERSION, "capabilities": {},
                "clientInfo": {"name": name, "version": "1"}
            }),
        )?;
        if init["protocolVersion"] != VERSION || !init["capabilities"]["tools"].is_object() {
            return Err(format!("{name} could not negotiate MCP tools"));
        }
        peer.send(json!({"jsonrpc":"2.0", "method":"notifications/initialized"}))?;
        Ok(peer)
    }

    fn send(&mut self, message: Value) -> Result<(), String> {
        let input = self.child.stdin.as_mut().ok_or("MCP input closed")?;
        input
            .write_all(format!("{message}\n").as_bytes())
            .map_err(|e| format!("MCP write failed: {e}"))
    }

    fn rpc(&mut self, method: &str, params: Value) -> Result<Value, String> {
        self.id += 1;
        self.send(json!({"jsonrpc":"2.0", "id":self.id, "method":method, "params":params}))?;
        let mut line = String::new();
        self.output
            .read_line(&mut line)
            .map_err(|e| e.to_string())?;
        let mut reply: Value = serde_json::from_str(&line)
            .map_err(|e| format!("Invalid {method} reply #{}: {e}", self.id))?;
        if reply["jsonrpc"] != "2.0" || reply["id"] != self.id {
            return Err(format!(
                "Expected JSON-RPC 2.0 for {method} #{}, received version {} and id {}",
                self.id, reply["jsonrpc"], reply["id"]
            ));
        }
        if let Some(error) = reply.get("error") {
            return Err(format!("{method} #{} failed: {error}", self.id));
        }
        if !reply["result"].is_object() {
            return Err(format!("Missing {method} result #{}", self.id));
        }
        Ok(reply["result"].take())
    }

    fn tool(&mut self, name: &str, args: Value) -> Result<Value, String> {
        let result = self.rpc("tools/call", json!({"name":name, "arguments":args}))?;
        let content = &result["content"][0];
        let text = content["text"]
            .as_str()
            .ok_or_else(|| format!("{name} returned no text"))?;
        if content["type"] != "text" || result["isError"] != false {
            return Err(format!("{name} failed: {text}"));
        }
        serde_json::from_str(text).map_err(|e| format!("Invalid {name} result: {e}"))
    }

    fn finish(mut self) -> Result<(), String> {
        // Child::wait closes stdin, letting the server exit its request loop.
        let status = self.child.wait().map_err(|e| e.to_string())?;
        if status.success() {
            Ok(())
        } else {
            Err(format!("MCP process exited with {status}"))
        }
    }
}

fn is_digest(s: &str) -> bool {
    s.len() == 64 && s.bytes().all(|b| b.is_ascii_hexdigit())
}

fn digest(value: &Value) -> Result<&str, String> {
    value
        .as_str()
        .filter(|s| is_digest(s))
        .ok_or_else(|| "Expected a full SHA-256 digest".into())
}

fn agree(a: &mut Peer, b: &mut Peer, handles: &[&str]) -> Result<Value, String> {
    let proposal = a.tool("sema_propose_context", json!({"refs":handles}))?;
    let verified = b.tool("sema_verify_context", json!({"context":proposal}))?;
    let bindings = proposal["bindings"]
        .as_array()
        .ok_or("Missing context bindings")?;
    if verified["verdict"] != "PROCEED"
        || verified["assurance"] != "full_hash"
        || verified["variant_checked"] != true
        || verified["count"] != handles.len()
        || verified["canonicalization"] != 3
        || verified["root_scheme"] != "sema-catalog-v1"
        || verified["variant_scheme"] != "sema-rattle-context-v1"
        || verified["bindings"] != proposal["bindings"]
        || bindings.len() != handles.len()
        || digest(&verified["catalog_root"])? != digest(&proposal["catalog_root"])?
        || digest(&verified["variant_hash"])? != digest(&proposal["variant_hash"])?
    {
        return Err("The two agents did not agree on the full context".into());
    }
    for (name, pair) in handles.iter().zip(bindings) {
        let prefix = format!("sema:{name}#mh:SHA-256:");
        if !pair[0]
            .as_str()
            .and_then(|id| id.strip_prefix(&prefix))
            .is_some_and(is_digest)
        {
            return Err(format!("Wrong definition binding for {name}"));
        }
        digest(&pair[1])?;
    }
    Ok(proposal)
}

fn examples(a: &mut Peer, b: &mut Peer, library: Library) -> Result<(), String> {
    let count = library.count();
    let cases = match library {
        Library::Bootstrap => include_str!("../../verification/rattle/fixtures/predicates.jsonl"),
        Library::AgentSkills => {
            include_str!("../../verification/rattle/skills/fixtures/predicates.jsonl")
        }
    };
    let mut positive = BTreeMap::new();
    let mut negative = BTreeMap::new();
    for line in cases.lines() {
        let mut case: Value = serde_json::from_str(line).map_err(|e| e.to_string())?;
        let batch = match case["expected"].as_bool() {
            Some(true) => &mut positive,
            Some(false) => &mut negative,
            None => return Err("Fixture missing expected result".into()),
        };
        let name = case["ref"]
            .as_str()
            .ok_or("Fixture missing ref")?
            .to_owned();
        if !case["inputs"].is_object()
            || batch.insert(name.clone(), case["inputs"].take()).is_some()
        {
            return Err(format!("Invalid or duplicate fixture for {name}"));
        }
    }
    if positive.len() != count || !positive.keys().eq(negative.keys()) {
        return Err(format!(
            "Expected one positive and one negative example for all {count} cards"
        ));
    }
    let names: Vec<_> = positive.keys().map(String::as_str).collect();
    let context = agree(a, b, &names)?;
    println!("A → B   All {count} cards match by full definition hash and rule hash.");
    for (batch, expected, verdict) in [(&positive, true, "PASS"), (&negative, false, "FAIL")] {
        let args = json!({"context":context, "observations":batch});
        for peer in [&mut *a, &mut *b] {
            let report = peer.tool("sema_coordinate", args.clone())?;
            let checks = report["checks"].as_array().ok_or("Missing check results")?;
            if checks.len() != count
                || report["result"] != verdict
                || report["variant_hash"] != context["variant_hash"]
            {
                return Err(format!(
                    "Expected {count} checks and batch verdict {verdict}"
                ));
            }
            for (i, check) in checks.iter().enumerate() {
                if check["handle"] != names[i]
                    || check["predicate_result"] != expected
                    || check["variant_sha256"] != context["bindings"][i][1]
                {
                    return Err(format!(
                        "{} failed its expected {expected} example",
                        names[i]
                    ));
                }
            }
        }
    }
    println!(
        "A + B   Both agents matched all {} examples. Each accepted {count} and rejected {count}.",
        count * 2
    );
    if library == Library::AgentSkills {
        let handle = "BehaviorTestSlices";
        let i = names
            .binary_search(&handle)
            .map_err(|_| "Missing demo skill")?;
        let failed = &negative[handle];
        let total = failed["n_slices"]
            .as_u64()
            .ok_or("Missing behavior count")?;
        let observed = failed["n_slices_with_test_failing_before_and_passing_after"]
            .as_u64()
            .ok_or("Missing failing-then-passing test count")?;
        println!("A + B   {handle} rejected an example where only {observed} of {total} behaviors");
        println!("        had a test that failed before implementation and passed afterward.");
        let changed = mismatch(b, handle, &context["bindings"][i])?;
        let mut altered = context;
        altered["bindings"][i][1] = json!(changed);
        let denied = b.tool("sema_verify_context", json!({"context":altered}))?;
        if denied["verdict"] != "HALT" || denied["variant_checked"] != false {
            return Err("Expected the altered context to halt coordination".into());
        }
        println!("B       HALT   Refused the altered context before running any checks on it.");
    }
    Ok(())
}

fn mismatch(b: &mut Peer, handle: &str, binding: &Value) -> Result<String, String> {
    let original = digest(&binding[1])?;
    let mut changed = original.to_owned();
    let digit = if changed.starts_with('0') { "1" } else { "0" };
    changed.replace_range(..1, digit);
    let reply = b.tool(
        "sema_handshake",
        json!({
            "ref":binding[0], "mode":"strict", "your_canonicalization":3, "your_variant":changed
        }),
    )?;
    if reply["verdict"] != "CONTRACT_MISMATCH"
        || reply["variant_checked"] != false
        || reply["full_sema_id"] != binding[0]
        || reply["variant_sha256"] != binding[1]
    {
        return Err(format!(
            "The synthetic {handle} disagreement was not detected"
        ));
    }
    println!(
        "\nA → B   Synthetic test. Keep the {handle} definition and change one digit of its rule hash."
    );
    println!("        {}… → {}…", &original[..8], &changed[..8]);
    println!("B       CONTRACT_MISMATCH");

    Ok(changed)
}

fn poll(a: &mut Peer, b: &mut Peer) -> Result<(), String> {
    let context = agree(a, b, &["Ballot", "Quorum", "Vote"])?;
    let binding = &context["bindings"][1];
    let changed = mismatch(b, "Quorum", binding)?;
    let mut poll = json!({
        "context":context, "members":["Ada","Ben","Cy"], "k":2, "deadline":10, "closed_at":12,
        "ballots":[
            {"voter":"Ada","support":true,"at":1},
            {"voter":"Ben","support":false,"at":2},
            {"voter":"Ben","support":true,"at":3},
            {"voter":"Eve","support":false,"at":4},
            {"voter":"Cy","support":true,"at":10},
            {"voter":"Ada","support":false,"at":11}
        ]
    });
    poll["context"]["bindings"][1][1] = Value::String(changed);
    let denied = b.rpc("tools/call", json!({"name":"sema_tally", "arguments":poll}))?;
    if denied["isError"] != true
        || !denied["content"][0]["text"]
            .as_str()
            .is_some_and(|text| text.contains("context"))
    {
        return Err("Expected the altered poll context to block the tally".into());
    }
    println!("B       Refused to tally the poll with the altered hash.");

    poll["context"]["bindings"][1][1] = binding[1].clone();
    let tally = a.tool("sema_tally", poll.clone())?;
    let replay = b.tool("sema_tally", poll)?;
    if tally != replay
        || tally["outcome"] != "APPROVE"
        || tally["ayes"] != 2
        || tally["nays"] != 1
        || tally["ignored"] != 3
        || tally["variant_hash"] != context["variant_hash"]
        || tally["roster_authenticated_here"] != false
    {
        return Err("Poll replays must agree on two yes, one no and three ignored ballots".into());
    }
    println!("\nA + B   Replayed six ballots using the agreed Ballot, Quorum and Vote rules.");
    println!("        Ada voted yes, Ben no, Cy yes at the deadline. Quorum required two.");
    println!("        Ignored a repeat vote, a nonmember and a late ballot.");
    println!("A + B   APPROVE  2–1   ·   Both agents used the supplied roster.");
    Ok(())
}

fn handoff(a: &mut Peer, b: &mut Peer) -> Result<(), String> {
    let context = agree(a, b, &["EffectBarrier", "TargetBinding"])?;
    let required = ["A", "B", "C", "D"];
    // The caller identifies distinct required effects. Peers check the supplied counts.
    for (workspace, reports, effects_ok, target_ok) in [
        (8, required, true, false),
        (7, ["A", "B", "C", "C"], false, true),
        (7, required, true, true),
    ] {
        let distinct = required.iter().filter(|id| reports.contains(id)).count();
        let args = json!({"context":context,"observations":{
            "TargetBinding":{
                "n_request_matches":1, "n_operation_matches":1,
                "n_requested_target_id":42, "n_operation_target_id":42,
                "n_requested_scope_id":7, "n_operation_scope_id":workspace,
                "request_resolved_without_routing_default":true,
                "n_binding_changes_since_check":0
            },
            "EffectBarrier":{
                "n_required_effects":required.len(), "n_distinct_required_effects_established":distinct,
                "n_credited_from_acknowledgement":0, "n_credited_from_wrong_run_or_target":0,
                "n_credited_after_deadline":0, "n_effects_contradicted":0
            }
        }});
        let expected = if effects_ok && target_ok {
            "PASS"
        } else {
            "FAIL"
        };
        for peer in [&mut *a, &mut *b] {
            let reply = peer.tool("sema_coordinate", args.clone())?;
            if reply["result"] != expected
                || reply["variant_hash"] != context["variant_hash"]
                || reply["checks"][0]["predicate_result"] != effects_ok
                || reply["checks"][1]["predicate_result"] != target_ok
            {
                return Err(format!(
                    "Unexpected handoff result for workspace {workspace}, {reports:?}"
                ));
            }
        }
    }
    println!("\nA + B   The next step needs item 42 in workspace 7 and four effects.");
    println!("        TargetBinding   FAIL   Item 42 is in workspace 8.");
    println!("        EffectBarrier   FAIL   Right workspace, but A B C C leaves D unconfirmed.");
    println!("        Both checks     PASS   Workspace 7, effects A B C D.");
    Ok(())
}

pub fn run(library: Library) -> Result<(), String> {
    let mut a = Peer::start("Agent A", library)?;
    let mut b = Peer::start("Agent B", library)?;
    println!(
        "Sema {}   ·   Two local agents connected over MCP\n",
        library.name()
    );
    examples(&mut a, &mut b, library)?;
    if library == Library::Bootstrap {
        handoff(&mut a, &mut b)?;
        poll(&mut a, &mut b)?;
    }
    a.finish()?;
    b.finish()
}
