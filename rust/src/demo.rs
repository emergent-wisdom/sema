//! A local client for two independent copies of this executable's MCP server.
//! A mixed Fourth Clamp run replaces one copy with a Rattle runtime that the
//! operator names on the command line.
use ed25519_dalek::SigningKey;
use rand_core::OsRng;
use sema_native::{sign_reading, Library};
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::io::{BufRead, BufReader, Write};
use std::path::Path;
use std::process::{Child, ChildStdout, Command, Stdio};
use std::time::{SystemTime, UNIX_EPOCH};

const VERSION: &str = "2025-11-25";
// The serverInfo names reported by mcp.rs and by the Rattle runtime.
const RUST_SERVER: &str = "sema-native";
const RATTLE_SERVER: &str = "sema-rattle";

struct Peer {
    name: String,
    server: Value,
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
    fn start(name: &str, library: Library, policy: Option<&str>) -> Result<Self, String> {
        let exe = std::env::current_exe().map_err(|e| e.to_string())?;
        let mut command = Command::new(exe);
        if library == Library::AgentSkills {
            command.args(["--library", library.name()]);
        }
        Self::connect(name, command, policy)
    }

    // The caller names the program. Peer messages and the environment never do.
    fn connect(name: &str, mut command: Command, policy: Option<&str>) -> Result<Self, String> {
        // A demo must never depend on the operator's real dock configuration.
        command.arg("mcp").env_remove("SEMA_EVIDENCE_POLICY");
        if let Some(policy) = policy {
            // The dock needs signed readings and Claims. A plain server offers neither.
            command
                .arg("--with-claims")
                .env("SEMA_EVIDENCE_POLICY", policy);
        }
        let mut child = command
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .map_err(|e| format!("Cannot start {name}: {e}"))?;
        let output = BufReader::new(child.stdout.take().expect("piped stdout"));
        let mut peer = Self {
            name: name.to_owned(),
            server: Value::Null,
            child,
            output,
            id: 0,
        };
        let mut init = peer.rpc(
            "initialize",
            json!({
                "protocolVersion": VERSION, "capabilities": {},
                "clientInfo": {"name": name, "version": "1"}
            }),
        )?;
        if init["protocolVersion"] != VERSION || !init["capabilities"]["tools"].is_object() {
            return Err(format!("{name} could not negotiate MCP tools"));
        }
        peer.server = init["serverInfo"].take();
        peer.send(json!({"jsonrpc":"2.0", "method":"notifications/initialized"}))?;
        Ok(peer)
    }

    fn version(&self) -> &str {
        self.server["version"].as_str().unwrap_or("unknown")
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
        let read = self.output.read_line(&mut line);
        if read.map_err(|e| e.to_string())? == 0 {
            return Err(format!(
                "{} closed its MCP output before answering {method} #{}",
                self.name, self.id
            ));
        }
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
        let review = b.tool("sema_coverage", json!({"ref":handle}))?;
        let clauses = &review["records"][handle]["clauses"];
        let limit = clauses[2]["note"]
            .as_str()
            .ok_or("Missing skill failure review")?;
        println!(
            "B       {}    {limit}",
            clauses[2]["status"]
                .as_str()
                .ok_or("Missing coverage status")?
        );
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

fn barrier_counts(required: usize, established: usize) -> Value {
    json!({
        "n_required_effects":required, "n_distinct_required_effects_established":established,
        "n_credited_from_acknowledgement":0, "n_credited_from_wrong_run_or_target":0,
        "n_credited_after_deadline":0, "n_effects_contradicted":0
    })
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
            "EffectBarrier":barrier_counts(required.len(), distinct)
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
    println!("A + B   TargetBinding blocked a write to item 42 in workspace 8.");
    println!("        The handoff passed in workspace 7 once all four effects were reported.");
    Ok(())
}

const CLAMPS: [&str; 4] = ["A", "B", "C", "D"];

fn now_ms() -> Result<u64, String> {
    let elapsed = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_err(|e| e.to_string())?;
    Ok(elapsed.as_millis() as u64)
}

// Only this supervisor plays the sensors. The MCP processes each receive
// the same public policy before either has a chance to send a message.
fn simulated_dock() -> Result<(String, [SigningKey; 4]), String> {
    let keys = std::array::from_fn(|_| SigningKey::generate(&mut OsRng));
    let mut required = json!({});
    for (effect, key) in CLAMPS.iter().zip(&keys) {
        let public: String = key
            .verifying_key()
            .as_bytes()
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        required[*effect] = json!({
            "source":format!("jaw-{effect}"), "key":public, "expected":"open"
        });
    }
    let start = now_ms()?;
    let policy = json!({
        "run":format!("departure-{start}"), "target":"saturn-liner",
        "start_ms":start, "deadline_ms":start + 60_000, "required":required
    });
    Ok((policy.to_string(), keys))
}

fn package(peer: &mut Peer, readings: &[Value]) -> Result<Value, String> {
    peer.tool(
        "sema_create_claim",
        json!({
            "claimed_count":CLAMPS.len(), "readings":readings
        }),
    )
}

fn ship_claim(ship: &mut Peer, readings: &[Value]) -> Result<Value, String> {
    let packet = package(ship, readings)?;
    if packet["readings"].as_array().map(Vec::as_slice) != Some(readings) {
        return Err("The ship did not forward the original sensor readings".into());
    }
    let labels: Vec<_> = readings
        .iter()
        .map(|r| r["effect"].as_str().unwrap_or("?"))
        .collect();
    println!("Ship    Signed readings    {}", labels.join(" "));
    Ok(packet)
}

// A relabeled reading must end in a tool error about its signature, never a verdict.
fn refuses_signature(peer: &mut Peer, packet: &Value) -> Result<bool, String> {
    let reply = peer.rpc(
        "tools/call",
        json!({
            "name":"sema_verify_claim", "arguments":{"packet":packet}
        }),
    )?;
    let text = reply["content"][0]["text"].as_str().unwrap_or_default();
    Ok(reply["isError"] == true && text.to_ascii_lowercase().contains("signature"))
}

// Compare every field apart from the two peers' local verification times.
fn without_time(mut report: Value) -> Result<Value, String> {
    let checked = report
        .as_object_mut()
        .and_then(|o| o.remove("checked_at_ms"));
    if !checked.is_some_and(|t| t.is_u64()) {
        return Err("Missing verification time".into());
    }
    Ok(report)
}

// The other direction with the same readings. Nell packages and the ship recounts.
fn return_trip(
    ship: &mut Peer,
    nell: &mut Peer,
    readings: &[Value],
    sent: &Value,
    verdict: &Value,
    binding: &Value,
) -> Result<(), String> {
    let packet = package(nell, readings)?;
    if packet != *sent || packet["ref"] != binding[0] || packet["variant_sha256"] != binding[1] {
        return Err("Rust and Rattle must build the same packet for the agreed rule".into());
    }
    let recount = ship.tool("sema_verify_claim", json!({"packet":packet}))?;
    if without_time(recount)? != without_time(verdict.clone())? {
        return Err("Rust and Rattle disagree on the signed claim verdict".into());
    }
    Ok(())
}

// The signed packet and the Claims replay answer two different questions.
// A replay checks a relation on counts. It cannot authenticate those counts.
fn clamp_claim(ship: &mut Peer, nell: &mut Peer, definition: &Value) -> Result<Value, String> {
    let args = json!({"ref":definition});
    let mapping = ship.tool("sema_claims", args.clone())?;
    if mapping != nell.tool("sema_claims", args)?
        || mapping["definition"] != *definition
        || mapping["definition_verification"] != "incomplete"
    {
        return Err("The agents disagree on the EffectBarrier mapping".into());
    }
    let link = &mapping["claims"]
        .as_array()
        .and_then(|items| {
            items
                .iter()
                .find(|item| item["name"] == "EffectsCountedOnce")
        })
        .ok_or("Missing the distinct-effects claim")?["link"];
    if link["definition"] != *definition {
        return Err("The claim belongs to a different word".into());
    }
    Ok(link.clone())
}

fn replay_counts(
    ship: &mut Peer,
    nell: &mut Peer,
    link: &Value,
    counts: &Value,
    expected: &str,
) -> Result<(), String> {
    let request = json!({
        "claim":link["claim"], "definition":link["definition"], "binding":link["binding"],
        "inputs":{
            "required":counts["n_required_effects"],
            "established_distinct":counts["n_distinct_required_effects_established"],
            "contradicted":counts["n_effects_contradicted"]
        }
    });
    let result = ship.tool("sema_replay_claim", request.clone())?;
    if result != nell.tool("sema_replay_claim", request)?
        || result["state"] != expected
        || result["binding_checked"] != true
        || result["link"] != *link
        || result["inputs_authenticated"] != false
        || result["action_authorized"] != false
        || result["dependencies_evaluated"] != false
        || result["definition_verification"] != "incomplete"
    {
        return Err("The distinct-effects replay or its scope did not match".into());
    }
    Ok(())
}

// In a mixed run the ship is the Rust runtime and Nell is the Rattle runtime.
// Each step then repeats in the other direction with the same readings.
fn tow(
    ship: &mut Peer,
    nell: &mut Peer,
    policy: &str,
    keys: &[SigningKey; 4],
    mixed: bool,
) -> Result<(), String> {
    println!("The Fourth Clamp   ·   Simulated sensors sign each reading with Ed25519");
    let context = agree(ship, nell, &["EffectBarrier"])?;
    let binding = &context["bindings"][0];
    let link = clamp_claim(ship, nell, &binding[0])?;
    println!("Nell, the tug’s agent, and the ship agree on EffectBarrier and its Rattle rule.");
    if mixed {
        if agree(nell, ship, &["EffectBarrier"])? != context {
            return Err("Rust and Rattle proposed different EffectBarrier contexts".into());
        }
        let definition = binding[0]
            .as_str()
            .and_then(|id| id.rsplit(':').next())
            .unwrap_or_default();
        let rule = digest(&binding[1])?;
        println!("Both    Rust and Rattle each proposed this context and verified the other’s.");
        println!("        Definition {definition:.8}…   ·   Rule {rule:.8}…");
    }
    println!();
    let counts = json!({
        "ref":binding[0], "your_variant":binding[1],
        "inputs":barrier_counts(CLAMPS.len(), CLAMPS.len())
    });
    let count_only = nell.tool("sema_check", counts.clone())?;
    if count_only["predicate_result"] != true || count_only["result_scope"] != "predicate_only" {
        return Err("Expected the reported count alone to satisfy EffectBarrier".into());
    }
    println!("Ship    “All four clamps are open. Start the tow.”");
    println!("Rule    PASS   EffectBarrier accepts the reported count of four.");
    replay_counts(ship, nell, &link, &counts["inputs"], "supported")?;
    println!("Claims  EffectsCountedOnce is supported by the reported numbers alone.");
    if mixed {
        let own = ship.tool("sema_check", counts)?;
        if own != count_only {
            return Err("Rust and Rattle disagree on the count-only check".into());
        }
    }
    println!("Nell    “Send the readings.”");

    // The radio retransmits C's signed observation while D is silent.
    let mut readings = Vec::new();
    for (effect, key) in CLAMPS.iter().zip(keys).take(3) {
        readings.push(sign_reading(
            policy,
            effect,
            now_ms()?,
            "reading",
            "open",
            key,
        )?);
    }
    readings.push(readings[2].clone());
    let mut packet = ship_claim(ship, &readings)?;
    let hold = nell.tool("sema_verify_claim", json!({"packet":packet}))?;
    if hold["result"] != "FAIL"
        || hold["claimed_count"] != 4
        || hold["established_count"] != 3
        || hold["claim_matches"] != false
        || hold["missing"] != json!(["D"])
        || hold["duplicates"] != json!(["C"])
        || hold["check"]["variant_sha256"] != binding[1]
        || hold["check"]["predicate_result"] != false
    {
        return Err("Nell must detect the duplicate C and missing D".into());
    }
    println!(
        "Nell    HOLD   {}/4 confirmed. C reported twice. D is missing.",
        hold["established_count"]
    );
    replay_counts(ship, nell, &link, &hold["inputs"], "contradicted")?;
    println!("Claims  Both agents replay the signed recount. Three distinct readings contradict the claim.");
    println!("        “Show me the one from D.”");
    if mixed {
        return_trip(ship, nell, &readings, &packet, &hold, binding)?;
        println!("Ship    HOLD   Rust recounted Rattle’s packet. Same missing D.");
    }

    // Keep C's signature but change both its effect and its alleged source.
    packet["readings"][3]["effect"] = json!("D");
    packet["readings"][3]["source"] = json!("jaw-D");
    if !refuses_signature(nell, &packet)? {
        return Err("Nell must reject C relabeled as D for an invalid signature".into());
    }
    println!("Test    HOLD   C relabeled as D. The signature fails.");
    if mixed && !refuses_signature(ship, &packet)? {
        return Err("Rust must also reject C relabeled as D for an invalid signature".into());
    }

    println!("Dock    A dockhand frees the jammed latch on D.");
    readings[3] = sign_reading(policy, "D", now_ms()?, "reading", "open", &keys[3])?;
    let complete = ship_claim(ship, &readings)?;
    let pass = nell.tool("sema_verify_claim", json!({"packet":complete}))?;
    if pass["result"] != "PASS"
        || pass["established_count"] != 4
        || pass["claim_matches"] != true
        || pass["missing"] != json!([])
        || pass["check"]["variant_sha256"] != binding[1]
        || pass["check"]["predicate_result"] != true
    {
        return Err("Expected four distinct, verified releases to pass".into());
    }
    if mixed {
        return_trip(ship, nell, &readings, &complete, &pass, binding)?;
    }
    replay_counts(ship, nell, &link, &pass["inputs"], "supported")?;
    println!(
        "Claims  Four distinct readings now support the same claim. Permission to act is separate."
    );
    println!(
        "Nell    PASS   {}/4 confirmed. “Starting the tow.”",
        pass["established_count"]
    );
    if mixed {
        println!("Ship    PASS   Rust verified the return packet. Four distinct releases.");
    }
    println!();
    Ok(())
}

pub fn fourth_clamp() -> Result<(), String> {
    run_demo(Library::Bootstrap, true)
}

/// Pair this runtime with the Rattle runtime behind the operator's launcher.
pub fn fourth_clamp_mixed(launcher: &Path) -> Result<(), String> {
    // Run exactly the named file. A bare name is never searched for on PATH.
    let launcher =
        std::path::absolute(launcher).map_err(|e| format!("Invalid --rattle path: {e}"))?;
    if !launcher.is_file() {
        return Err(format!("No Rattle launcher at {}", launcher.display()));
    }
    let (policy, keys) = simulated_dock()?;
    let mut rust = Peer::start("Rust agent", Library::Bootstrap, Some(&policy))?;
    let mut rattle = Peer::connect("Rattle agent", Command::new(&launcher), Some(&policy))?;
    let (ours, theirs) = (&rust.server["name"], &rattle.server["name"]);
    if ours == theirs || *ours != RUST_SERVER || *theirs != RATTLE_SERVER {
        return Err(format!(
            "Expected {RUST_SERVER} and {RATTLE_SERVER} servers, found {ours} and {theirs}"
        ));
    }
    let (native, external) = (rust.version(), rattle.version());
    println!(
        "Sema {}   ·   One Rust and one Rattle agent connected over MCP",
        Library::Bootstrap.name()
    );
    println!("Ship    Rust     {RUST_SERVER} {native}");
    println!(
        "Nell    Rattle   {RATTLE_SERVER} {external}   ·   {} mcp --with-claims",
        launcher.display()
    );
    println!();
    tow(&mut rust, &mut rattle, &policy, &keys, true)?;
    rust.finish()?;
    rattle.finish()?;
    println!("Rust and Rattle agreed in both directions on the rule, packets and verdicts.");
    Ok(())
}

pub fn run(library: Library) -> Result<(), String> {
    run_demo(library, false)
}

/// A scripted handoff. The received copy is edited in memory, never in a catalog.
pub fn definition() -> Result<(), String> {
    const WORD: &str = "ObjectionWindow";
    const APPROVAL: &str = "Any separate requirement for explicit approval still applies.";
    let mut a = Peer::start("A", Library::Bootstrap, None)?;
    let mut b = Peer::start("B", Library::Bootstrap, None)?;
    for peer in [&mut a, &mut b] {
        if peer.tool("sema_root", json!({}))?["canonicalization"] != 3 {
            return Err("Both agents must use canonicalization v3".into());
        }
    }
    let agreed = a.tool("sema_lookup", json!({"ref":WORD}))?;
    let id = agreed["sema_id"].as_str().ok_or("Missing agreed ID")?;
    let mut copy = agreed.clone();
    copy["invariants"]
        .as_array_mut()
        .ok_or("Missing invariants")?
        .retain(|sentence| *sentence != APPROVAL);
    println!("Sema  /  The missing approval");
    println!("Two local programs follow a script. No AI model is running.");
    println!("\nThe deadline passed. Nobody objected to archiving the folder.");
    println!("A separate team policy requires the owner's approval. It hasn't arrived.");
    println!("\nA  We agreed on {WORD}. Its ID is a hash of the definition.\n   {id}");

    // B's library also holds the original, so comparing IDs alone would match.
    // The received text itself has to fail.
    let refused = b.rpc(
        "tools/call",
        json!({"name":"sema_validate", "arguments":{"card":copy}}),
    )?;
    if refused["isError"] != true
        || !refused["content"][0]["text"]
            .as_str()
            .is_some_and(|text| text.contains("sema_id disagrees"))
    {
        return Err("Expected rejection of edited text under the original ID".into());
    }
    let fields = copy.as_object_mut().ok_or("Expected a card")?;
    for label in ["sema_id", "sema_ref", "sema_stub"] {
        fields.remove(label);
    }
    let revised = b.tool("sema_validate", json!({"card":copy}))?;
    let other = revised["sema_id"].as_str().ok_or("Missing revised ID")?;
    let compare = |id: &str| json!({"ref":id, "strict":true, "your_canonicalization":3});
    if revised["valid"] != true
        || other == id
        || b.tool("sema_handshake", compare(other))?["verdict"] != "HALT"
    {
        return Err("Expected the changed definition to stop the handoff".into());
    }
    println!("B  I received a copy labeled with that ID. Its text gives a different one,");
    println!("   so I can't use it for this agreement.\n   {other}");

    let original = b.tool("sema_lookup", json!({"ref":id}))?;
    let verified = b.tool("sema_validate", json!({"card":original}))?;
    let sentences = |card: &Value| card["invariants"].as_array().cloned().unwrap_or_default();
    let received = sentences(&copy);
    let lost: Vec<_> = sentences(&original)
        .into_iter()
        .filter(|sentence| !received.contains(sentence))
        .collect();
    if verified["valid"] != true || verified["sema_id"] != id || lost != [APPROVAL] {
        return Err("The local original could not be verified. Request the exact card.".into());
    }
    let matched = b.tool("sema_handshake", compare(id))?;
    if matched["verdict"] != "PROCEED"
        || matched["assurance"] != "full_hash"
        || matched["full_sema_id"] != id
        || matched["variant_checked"] != false
    {
        return Err("Expected agreement on the definition alone".into());
    }
    a.finish()?;
    b.finish()?;
    println!("B  I found the original in my own library and checked it against the agreed ID.");
    println!("   The copy had lost one sentence.");
    println!("   “{APPROVAL}”");
    println!("   Without it, a passed deadline looks like permission.");
    println!("\nBoth hold the agreed definition. No executable rule was checked.");
    println!("Decision  HOLD. Wait for the owner's approval. No files were moved.");
    Ok(())
}

fn run_demo(library: Library, clamp_only: bool) -> Result<(), String> {
    let dock = (library == Library::Bootstrap)
        .then(simulated_dock)
        .transpose()?;
    let policy = dock.as_ref().map(|(policy, _)| policy.as_str());
    let mut a = Peer::start("Agent A", library, policy)?;
    let mut b = Peer::start("Agent B", library, policy)?;
    println!(
        "Sema {}   ·   Two local agents connected over MCP\n",
        library.name()
    );
    if let Some((policy, keys)) = dock {
        tow(&mut a, &mut b, &policy, &keys, false)?;
    }
    if !clamp_only {
        examples(&mut a, &mut b, library)?;
        if library == Library::Bootstrap {
            handoff(&mut a, &mut b)?;
            poll(&mut a, &mut b)?;
        }
    }
    a.finish()?;
    b.finish()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_mixed_run_expects_the_name_this_runtime_reports() {
        let request = json!({
            "jsonrpc":"2.0", "id":1, "method":"initialize",
            "params":{"protocolVersion":VERSION}
        });
        let mut runtime = sema_native::Sema::open(None).unwrap();
        let reply = runtime.rpc(&request.to_string()).unwrap();
        let reply: Value = serde_json::from_str(&reply).unwrap();
        assert_eq!(reply["result"]["protocolVersion"], VERSION);
        assert_eq!(reply["result"]["serverInfo"]["name"], RUST_SERVER);
        assert!(RATTLE_SERVER.starts_with("sema-") && !RUST_SERVER.contains("rattle"));
    }

    #[test]
    fn verdicts_agree_by_value_whatever_the_key_order_or_check_time() {
        let parse = |text: &str| serde_json::from_str::<Value>(text).unwrap();
        let rust = parse(
            r#"{"result":"FAIL","missing":["D"],"checked_at_ms":1,"check":{"predicate_result":false}}"#,
        );
        let mut rattle = parse(
            r#"{"check":{"predicate_result":false},"checked_at_ms":2,"missing":["D"],"result":"FAIL"}"#,
        );
        let expected = without_time(rust).unwrap();
        assert_eq!(expected, without_time(rattle.clone()).unwrap());
        rattle["check"]["predicate_result"] = json!(true);
        assert_ne!(expected, without_time(rattle.clone()).unwrap());
        rattle["check"]["predicate_result"] = json!(false);
        rattle["missing"] = json!([]);
        assert_ne!(expected, without_time(rattle).unwrap());
        assert!(without_time(json!({})).is_err());
        assert!(without_time(json!({"checked_at_ms":"2"})).is_err());
    }
}
