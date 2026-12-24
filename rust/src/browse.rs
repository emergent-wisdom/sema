// Browsing renders the human-facing overlay. Identity checks always use the
// unrendered Bootstrap card, including the original dependency references.
use crate::json::{quote, Value};
use crate::{boot, field, find};

fn error(message: &str) -> String {
    format!("{{\"error\":{}}}", quote(message))
}

fn integer(args: &Value, key: &str, default: i64) -> Result<i64, String> {
    match args.get(key) {
        None => Ok(default),
        Some(Value::Num(n)) => n
            .parse::<i64>()
            .map_err(|_| format!("Expected integer {}", key)),
        _ => Err(format!("Expected integer {}", key)),
    }
}

fn scope<'a>(args: &'a Value, key: &str) -> Result<&'a str, String> {
    match args.get(key) {
        Some(Value::Str(s)) => Ok(s.as_str()),
        Some(Value::Null) | None => Ok(""),
        _ => Err(format!("Expected string {}", key)),
    }
}

fn name(reference: &str) -> &str {
    let raw = reference.strip_prefix("sema:").unwrap_or(reference);
    raw.split_once('#').map(|pair| pair.0).unwrap_or(raw)
}

fn folded(text: &str) -> String {
    text.replace("_", "").to_ascii_lowercase()
}

fn template_id(key: &str, aliases: &[(String, usize)], rows: &[Value]) -> Option<usize> {
    let normalized = folded(key);
    for (alias, id) in aliases {
        if alias == key || folded(alias) == normalized {
            return Some(*id);
        }
    }
    if let Some(id) = find(key, rows) {
        return Some(id);
    }
    rows.iter()
        .position(|row| folded(field(row, "handle")) == normalized)
}

fn render(text: &str, aliases: &[(String, usize)], rows: &[Value]) -> String {
    let mut out = String::new();
    let mut rest = text;
    while let Some((before, tail)) = rest.split_once("{{") {
        let Some((inside, after)) = tail.split_once("}}") else {
            break;
        };
        out.push_str(before);
        let key = inside.trim();
        if key
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '#')
        {
            if let Some(id) = template_id(name(key), aliases, rows) {
                out.push_str(field(boot(&rows[id]), "sema_ref"));
                rest = after;
                continue;
            }
        }
        out.push_str("{{");
        out.push_str(inside);
        out.push_str("}}");
        rest = after;
    }
    out.push_str(rest);
    out
}

fn overlay(card: &Value, rows: &[Value]) -> (Value, Vec<usize>) {
    let mut result = card.clone();
    let mut aliases = Vec::new();
    let mut children = Vec::new();
    if let Value::Obj(fields) = &mut result {
        for (key, value) in fields.iter_mut() {
            if key == "dependencies" {
                if let Value::Obj(groups) = value {
                    for (_, group) in groups {
                        if let Value::Obj(items) = group {
                            for (alias, target) in items {
                                if let Some(id) = find(name(target.text().unwrap_or("")), rows) {
                                    children.push(id);
                                    aliases.push((alias.clone(), id));
                                    *target =
                                        Value::Str(field(boot(&rows[id]), "sema_ref").to_string());
                                }
                            }
                        }
                    }
                }
            }
        }
        for (key, value) in fields {
            match key.as_str() {
                "handle" => *value = Value::Str(field(card, "sema_ref").to_string()),
                "gloss" | "mechanism" | "invariants" | "usage_examples" | "preconditions"
                | "postconditions" | "failure_modes" => match value {
                    Value::Str(s) => *s = render(s, &aliases, rows),
                    Value::List(items) => {
                        for item in items {
                            if let Value::Str(s) = item {
                                *s = render(s, &aliases, rows);
                            }
                        }
                    }
                    _ => {}
                },
                "_meta" => {
                    if let Value::Obj(meta) = value {
                        // Keep search examples out of expanded dependency trees.
                        // A lookup still returns the complete, unmodified card.
                        meta.retain(|pair| pair.0.as_str() != "situations");
                        for (k, v) in meta {
                            if k == "related" {
                                if let Value::List(items) = v {
                                    for item in items {
                                        let raw = item.text().unwrap_or("");
                                        let h =
                                            raw.split_once('#').map(|part| part.0).unwrap_or(raw);
                                        if let Some(id) = find(h, rows) {
                                            *item = Value::Str(
                                                field(boot(&rows[id]), "sema_ref").to_string(),
                                            );
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                _ => {}
            }
        }
    }
    (result, children)
}

fn concrete(handle: &str, rows: &[Value]) -> Option<usize> {
    if handle.contains('(') && handle.contains(')') {
        for (i, row) in rows.iter().enumerate() {
            if let Some(Value::List(signatures)) = boot(row).get("signature") {
                if signatures
                    .iter()
                    .any(|sig| sig.text() == Some(handle.trim()))
                {
                    return Some(i);
                }
            }
        }
        return None;
    }
    find(handle, rows)
}

pub fn resolve(args: &Value, state: &crate::session::Session) -> Result<String, String> {
    let rows = &state.rows;
    let handle = args
        .get("handle")
        .and_then(|v| v.text())
        .ok_or("Expected handle")?;
    let depth = integer(args, "depth", 1)?;
    let pinned = handle.contains('#');
    let found = if pinned {
        crate::protocol::resolve(handle, rows)
    } else {
        concrete(handle, rows).ok_or(format!("Pattern '{}' not found", handle))
    };
    let start = match found {
        Ok(id) => id,
        Err(why) => return Ok(error(&why)),
    };
    let root = if pinned {
        field(&rows[start], "handle")
    } else {
        handle
    };
    let mut queue = vec![(start, 0i64)];
    let mut seen = vec![false; rows.len()];
    seen[start] = true;
    let mut patterns = Vec::new();
    let mut coverage = std::collections::BTreeMap::new();
    let mut at = 0;
    while at < queue.len() {
        let (id, hops) = queue[at];
        let (pattern, children) = overlay(boot(&rows[id]), rows);
        coverage.insert(
            field(&rows[id], "handle"),
            state.reviews.get(id).map(|r| &r.summary),
        );
        patterns.push((field(&rows[id], "handle").to_string(), pattern));
        if hops < depth {
            for next in children {
                if !seen[next] {
                    seen[next] = true;
                    queue.push((next, hops + 1));
                }
            }
        }
        at += 1;
    }
    Ok(format!(
        "{{\"root\":{},\"depth\":{},\"patterns\":{},\"count\":{},\"coverage\":{}}}",
        quote(root),
        depth,
        Value::Obj(patterns).encode(),
        queue.len(),
        serde_json::json!(coverage)
    ))
}

pub fn tree(args: &Value, rows: &[Value]) -> Result<String, String> {
    let layer = scope(args, "layer")?;
    let category = scope(args, "category")?;
    let verbose = match args.get("verbose") {
        None => false,
        Some(Value::Bool(b)) => *b,
        _ => return Err("Expected boolean verbose".to_string()),
    };
    // Tree filters use exact labels. Search filters are case-insensitive.
    let mut layers = Vec::new();
    let mut groups: Vec<(&str, &str, Vec<String>)> = Vec::new();
    let mut total = 0;
    for row in rows {
        let card = boot(row);
        let l = field(card, "sema_layer");
        let c = field(card, "sema_category");
        if (!layer.is_empty() && l != layer) || (!category.is_empty() && c != category) {
            continue;
        }
        let h = field(row, "handle");
        let gloss = field(card, "gloss");
        let entry = if verbose && !gloss.is_empty() {
            format!("{}: {}", h, gloss)
        } else {
            h.to_string()
        };
        if !layers.contains(&l) {
            layers.push(l);
        }
        if let Some(group) = groups.iter_mut().find(|g| g.0 == l && g.1 == c) {
            group.2.push(entry);
        } else {
            groups.push((l, c, vec![entry]));
        }
        total += 1;
    }
    let mut tree = Vec::new();
    let mut names = Vec::new();
    for l in layers {
        let mut categories = Vec::new();
        for (parent, label, entries) in &mut groups {
            if *parent == l {
                entries.sort_unstable();
                let items = entries.iter().map(|s| Value::Str(s.clone())).collect();
                categories.push((label.to_string(), Value::List(items)));
            }
        }
        names.push(Value::Str(l.to_string()));
        tree.push((l.to_string(), Value::Obj(categories)));
    }
    Ok(format!("{{\"tree\":{},\"total_patterns\":{},\"layers\":{},\"filter\":{{\"layer\":{},\"category\":{},\"verbose\":{}}}}}",
               Value::Obj(tree).encode(), total, Value::List(names).encode(),
               args.get("layer").unwrap_or(&Value::Null).encode(),
               args.get("category").unwrap_or(&Value::Null).encode(), verbose))
}

// Pattern-to-pattern edges in the pinned export. A dependency, specialization,
// signature and metadata link may independently point to the same neighbor.
struct Graph {
    outgoing: Vec<Vec<usize>>,
    incoming: Vec<Vec<usize>>,
    degree: Vec<usize>,
    edges: usize,
}

fn links(card: &Value, rows: &[Value]) -> Vec<usize> {
    let mut out = Vec::new();
    if let Some(Value::Obj(groups)) = card.get("dependencies") {
        for (_, group) in groups {
            if let Value::Obj(items) = group {
                for (_, target) in items {
                    if let Some(id) = find(name(target.text().unwrap_or("")), rows) {
                        out.push(id);
                    }
                }
            }
        }
    }
    if let Some(id) = find(name(field(card, "extends")), rows) {
        out.push(id);
    }
    let mut related = Vec::new();
    if let Some(Value::List(items)) = card.get("_meta").and_then(|m| m.get("related")) {
        for item in items {
            if let Some(id) = find(name(item.text().unwrap_or("")), rows) {
                if !related.contains(&id) {
                    related.push(id);
                }
            }
        }
    }
    out.extend(related);
    let mut signatures = Vec::new();
    if let Some(Value::List(items)) = card.get("signature") {
        for item in items {
            for token in item
                .text()
                .unwrap_or("")
                .split(|c: char| !c.is_alphanumeric() && c != '_')
            {
                if !token.is_empty() {
                    if let Some(id) = find(token, rows) {
                        if !signatures.contains(&id) {
                            signatures.push(id);
                        }
                    }
                }
            }
        }
    }
    out.extend(signatures);
    out
}

fn graph(rows: &[Value]) -> Graph {
    let mut outgoing = vec![Vec::new(); rows.len()];
    let mut incoming = vec![Vec::new(); rows.len()];
    let mut degree = vec![0usize; rows.len()];
    let mut edges = 0;
    for i in 0..rows.len() {
        for j in links(boot(&rows[i]), rows) {
            edges += 1;
            degree[i] += 1;
            degree[j] += 1;
            if !outgoing[i].contains(&j) {
                outgoing[i].push(j);
                incoming[j].push(i);
            }
        }
        outgoing[i].sort_unstable();
    }
    Graph {
        outgoing,
        incoming,
        degree,
        edges,
    }
}

fn prominent(ids: &[usize], graph: &Graph) -> Vec<usize> {
    let mut top = ids.to_vec();
    top.sort_unstable_by(|a, b| graph.degree[*b].cmp(&graph.degree[*a]).then(a.cmp(b)));
    top.truncate(5);
    top
}

fn neighbors(ids: &[usize], rows: &[Value]) -> String {
    let mut items = Vec::new();
    for &id in ids {
        let card = boot(&rows[id]);
        items.push(format!(
            "{{\"handle\":{},\"sema_ref\":{},\"gloss\":{}}}",
            quote(field(card, "handle")),
            quote(field(card, "sema_ref")),
            quote(field(card, "gloss"))
        ));
    }
    format!("[{}]", items.join(","))
}

pub fn graph_skeleton(_args: &Value, rows: &[Value]) -> Result<String, String> {
    if rows.is_empty() {
        return Ok(quote("Empty graph."));
    }
    let g = graph(rows);
    let mut groups: Vec<(String, usize)> = Vec::new();
    for row in rows {
        let card = boot(row);
        let region = format!(
            "{}/{}",
            field(card, "sema_layer"),
            field(card, "sema_category")
        );
        if let Some(group) = groups.iter_mut().find(|g| g.0 == region) {
            group.1 += 1;
        } else {
            groups.push((region, 1));
        }
    }
    groups.sort_unstable_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    let mut out = format!("{}n {}e (pattern graph)\n\nRegions:\n", rows.len(), g.edges);
    for (i, group) in groups.iter().take(7).enumerate() {
        out.push_str(&format!("  {} ({}) [R{}]\n", group.0, group.1, i));
    }
    if groups.len() > 7 {
        out.push_str(&format!("  +{} smaller\n", groups.len() - 7));
    }
    let ids: Vec<usize> = (0..rows.len()).collect();
    let mut hubs = Vec::new();
    for id in prominent(&ids, &g) {
        hubs.push(field(&rows[id], "handle"));
    }
    out.push_str(&format!(
        "\nHubs: {}\n\n→ sema_tree() or sema_search() for details",
        hubs.join(" · ")
    ));
    Ok(quote(&out))
}

// Sema's keyword ranking. The export contains no embedding index. Whole
// phrases compete with a stemmed match weighted by global document frequency.
const STOPWORDS: &str = "a an and are as at be been but by can could did do does for from had has have how i if in into is it its itself may might my no not of on or our should so still than that the their them then there these they this those to was we were what when where which who why will with would you your";
const FIELDS: [&str; 4] = ["handle", "signature", "gloss", "mechanism"];
const WEIGHTS: [f64; 4] = [1.0, 0.75, 0.70, 0.55];

fn stem(word: &str) -> String {
    // Apply the same rules to queries and cards, including "stopping",
    // "crashes" and "triggering".
    for ending in ["ches", "shes", "sses", "xes"] {
        if word.len() >= 5 && word.ends_with(ending) {
            return word[..word.len() - 2].to_string();
        }
    }
    for suffix in ["ies", "ied", "ings", "ing", "ed", "s"] {
        if word.len() >= 3 + suffix.len() && word.ends_with(suffix) {
            let base = &word[..word.len() - suffix.len()];
            if suffix == "ies" || suffix == "ied" {
                return format!("{}y", base);
            }
            if base.len() >= 5 && base.ends_with("er") {
                return base[..base.len() - 2].to_string();
            }
            if suffix != "s" && base.len() > 3 {
                let last = base.as_bytes()[base.len() - 1];
                if last == base.as_bytes()[base.len() - 2] && b"bdgmnprtv".contains(&last) {
                    return base[..base.len() - 1].to_string();
                }
            }
            return base.to_string();
        }
    }
    if word.len() >= 5 && word.ends_with("er") {
        return word[..word.len() - 2].to_string();
    }
    word.to_string()
}

fn words(query: &str) -> (Vec<String>, Vec<String>) {
    let mut result = Vec::new();
    let mut labels = Vec::new();
    for token in query.split(|c: char| !c.is_ascii_alphanumeric()) {
        if token.len() < 3 || STOPWORDS.split(' ').any(|w| w == token) {
            continue;
        }
        let word = stem(token);
        if !result.contains(&word) {
            result.push(word);
            labels.push(token.to_string());
        }
        if result.len() == 16 {
            break;
        }
    }
    (result, labels)
}

fn word_char(c: Option<char>) -> bool {
    match c {
        Some(ch) => ch == '_' || ch.is_alphanumeric(),
        None => false,
    }
}

fn phrase(text: &str, query: &str, weight: f64) -> f64 {
    let mut count = 0;
    let mut whole = false;
    for (pos, _) in text.match_indices(query) {
        count += 1;
        if word_char(text[..pos].chars().next_back()) != word_char(query.chars().next())
            && word_char(text[pos + query.len()..].chars().next())
                != word_char(query.chars().next_back())
        {
            whole = true;
        }
    }
    if count == 0 {
        return 0.0;
    }
    let base = if whole { weight } else { weight * 0.6 };
    (base + 0.05 * (count as f64).log2()).min(1.0)
}

struct Match {
    id: usize,
    score: f64,
    hits: Vec<f64>,
    fields: Vec<&'static str>,
    hint: String,
}

fn match_terms(text: &str, terms: &[String], weight: f64, hits: &mut [f64]) -> bool {
    let mut matched = false;
    for token in text.split(|c: char| !c.is_ascii_alphanumeric()) {
        if token.len() < 3 {
            continue;
        }
        let word = stem(token);
        for (j, term) in terms.iter().enumerate() {
            let key = term.as_str();
            let hit = if word == key {
                weight
            } else if key.len() >= 4 && word.starts_with(key) {
                weight * 0.6
            } else {
                continue;
            };
            hits[j] = hits[j].max(hit);
            matched = true;
        }
    }
    matched
}

// Situations are optional search hints. They can change without changing
// the definition. Never use them to resolve a reference or check a claim.
fn situations(card: &Value, query: &str, terms: &[String], item: &mut Match) {
    let meta = match card.get("_meta") {
        Some(v) => v,
        None => return,
    };
    let hints = match meta.get("situations") {
        Some(Value::List(list)) => list,
        _ => return,
    };
    let mut best = 0.0;
    for hint in hints.iter().take(3) {
        let raw = hint.text().unwrap_or("");
        if raw.is_empty() || raw.len() > 240 {
            continue;
        }
        let text = raw.to_lowercase();
        let mut hits = vec![0.0; terms.len()];
        match_terms(&text, terms, 0.70, &mut hits);
        let mut relevance = 0.0;
        if terms.len() > 1 && text.contains(query) {
            item.score = item.score.max(0.70);
            relevance = 1.0;
        }
        for (total, hit) in item.hits.iter_mut().zip(hits) {
            *total = total.max(hit);
            relevance += hit;
        }
        if relevance > best {
            best = relevance;
            item.hint = raw.to_string();
        }
    }
    if !item.hint.is_empty() {
        item.fields.push("situations");
    }
}

fn score(id: usize, card: &Value, query: &str, terms: &[String]) -> Match {
    let mut item = Match {
        id,
        score: 0.0,
        hits: vec![0.0; terms.len()],
        fields: Vec::new(),
        hint: String::new(),
    };
    let mut signatures = Vec::new();
    if let Some(Value::List(list)) = card.get("signature") {
        for sig in list {
            signatures.push(sig.text().unwrap_or(""));
        }
    }
    let signature = signatures.join(" ");
    for k in 0..FIELDS.len() {
        let raw = if k == 1 {
            signature.as_str()
        } else {
            field(card, FIELDS[k])
        };
        let mut text = raw.to_lowercase();
        let exact = phrase(&text, query, WEIGHTS[k]);
        item.score = item.score.max(exact);
        if k == 0 {
            // Compound names also participate as individual words.
            text.push(' ');
            for ch in raw.chars() {
                if ch.is_ascii_uppercase() {
                    text.push(' ');
                }
                text.push(ch.to_ascii_lowercase());
            }
        }
        let weight = if k == 0 { 0.9 } else { WEIGHTS[k] };
        if match_terms(&text, terms, weight, &mut item.hits) || exact > 0.0 {
            item.fields.push(FIELDS[k]);
        }
    }
    situations(card, query, terms, &mut item);
    item
}

// A question points to the card whose search examples include that question.
// Both ends are optional. A stale pointer never expands the dependency graph.
fn see_also(card: &Value, rows: &[Value]) -> Vec<String> {
    let mut links = Vec::new();
    let Some(Value::List(items)) = card.get("_meta").and_then(|m| m.get("see_also")) else {
        return links;
    };
    for pair in items.iter().take(3) {
        let target = field(pair, "handle");
        let question = field(pair, "question");
        if target == field(card, "handle") || question.is_empty() || question.len() > 240 {
            continue;
        }
        let Some(id) = find(target, rows) else {
            continue;
        };
        let meta = boot(&rows[id]).get("_meta");
        if let Some(Value::List(hints)) = meta.and_then(|m| m.get("situations")) {
            for hint in hints.iter().take(3) {
                if hint.text() == Some(question) {
                    let link = format!(
                        "{{\"handle\":{},\"question\":{}}}",
                        quote(target),
                        quote(question)
                    );
                    if !links.contains(&link) {
                        links.push(link);
                    }
                    break;
                }
            }
        }
    }
    links
}

fn result(item: &Match, graph: &Graph, rows: &[Value], labels: &[String]) -> String {
    let id = item.id;
    let card = boot(&rows[id]);
    let mut attr = Vec::new();
    for key in ["handle", "sema_ref"] {
        attr.push(format!("{}:{}", quote(key), quote(field(card, key))));
    }
    for key in ["layer", "category"] {
        attr.push(format!(
            "{}:{}",
            quote(key),
            quote(field(card, &format!("sema_{}", key)))
        ));
    }
    for key in ["gloss", "mechanism"] {
        attr.push(format!(
            "{}:{}",
            quote(key),
            quote(&render(field(card, key), &[], rows))
        ));
    }
    let mut fields = Vec::new();
    for key in &item.fields {
        fields.push(quote(key));
    }
    let mut matched = Vec::new();
    for (label, hit) in labels.iter().zip(&item.hits) {
        if *hit > 0.0 {
            matched.push(quote(label));
        }
    }
    attr.push(format!("\"matched_terms\":[{}]", matched.join(",")));
    if !item.hint.is_empty() {
        attr.push(format!("\"search_hint\":{}", quote(&item.hint)));
    }
    let other = see_also(card, rows);
    if !other.is_empty() {
        attr.push(format!("\"see_also\":[{}]", other.join(",")));
    }
    attr.push(format!(
        "\"score\":{:.3},\"source\":\"keyword\",\"matched_fields\":[{}]",
        item.score,
        fields.join(",")
    ));
    let deps = &graph.outgoing[id];
    let consumers = prominent(&graph.incoming[id], graph);
    if !deps.is_empty() || !consumers.is_empty() {
        attr.push(format!(
            "\"graph_context\":{{\"dependencies\":{},\"used_by\":{}}}",
            neighbors(deps, rows),
            neighbors(&consumers, rows)
        ));
    }
    format!("{{{}}}", attr.join(","))
}

fn id_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || "_#:-".contains(c)
}

// Ordinary text can hold C#, issue#42 or the fragment of a web address. A card
// ID says sema: or mh:, or puts four or more characters after a card's name.
fn card_id(run: &str, raw: &str, rows: &[Value]) -> bool {
    let Some((name, rest)) = run.split_once('#') else {
        return false;
    };
    let digest = rest.split_once('#').map(|p| p.0).unwrap_or(rest);
    if name.starts_with("sema:") || digest.to_ascii_lowercase().starts_with("mh:") {
        return true;
    }
    // A complete ID can also name a card that this library doesn't have.
    let complete = run == raw
        && crate::author::handle_ok(name)
        && digest.len() <= 64
        && digest.chars().all(|c| "0123456789abcdefABCDEF".contains(c));
    digest.len() >= 4 && (complete || find(name, rows).is_some())
}

// An ID is a request for a particular card. Only unqualified text can
// enter fuzzy ranking. Keep the original spelling all the way to resolve.
fn exact(
    raw: &str,
    want_layer: &str,
    want_category: &str,
    limit: usize,
    rows: &[Value],
) -> Result<Option<String>, String> {
    let Some((name, suffix)) = raw.split_once('#') else {
        return Ok(None);
    };
    let bare_stub = name.is_empty()
        && suffix.len() == 4
        && suffix.chars().all(|c| "0123456789abcdefABCDEF".contains(c));
    if !bare_stub {
        if !raw
            .split(|c: char| !id_char(c))
            .any(|run| card_id(run, raw, rows))
        {
            return Ok(None);
        }
        if suffix.contains('#') || !raw.chars().all(id_char) {
            return Err("Search one card ID by itself. Keep the original ID intact.".to_string());
        }
    }
    let mut ids = Vec::new();
    if bare_stub {
        // A four-digit hint can select several unrelated words.
        for (i, row) in rows.iter().enumerate() {
            if field(boot(row), "sema_stub").eq_ignore_ascii_case(suffix) {
                ids.push(i);
            }
        }
    } else {
        let Ok(id) = crate::protocol::resolve(raw, rows) else {
            let (local, hash) = crate::protocol::split(raw);
            if let Some((_, action)) = crate::protocol::older(local, &hash, rows) {
                return Err(action);
            }
            let why = if find(local, rows).is_some() {
                "A card with the same name has a different ID. Do not substitute it."
            } else {
                "This library has no card with that name."
            };
            return Err(format!(
                "Exact card not found. {} Ask for the original JSON and full ID.",
                why
            ));
        };
        ids.push(id);
    }
    let (_, hash) = crate::protocol::split(raw);
    let kind = if hash.len() == 4 { "short" } else { "full" };
    let mut hits = Vec::new();
    for &id in &ids {
        let card = boot(&rows[id]);
        let layer = field(card, "sema_layer");
        let category = field(card, "sema_category");
        if (!want_layer.is_empty() && !layer.eq_ignore_ascii_case(want_layer))
            || (!want_category.is_empty() && !category.eq_ignore_ascii_case(want_category))
        {
            continue;
        }
        hits.push(format!(
            "{{\"handle\":{},\"sema_ref\":{},\"sema_id\":{},\"reference_match\":{},\"gloss\":{},\"mechanism\":{},\"layer\":{},\"category\":{},\"score\":1.000,\"source\":\"reference\"}}",
            quote(field(card, "handle")),
            quote(field(card, "sema_ref")),
            quote(field(card, "sema_id")),
            quote(kind),
            quote(&render(field(card, "gloss"), &[], rows)),
            quote(&render(field(card, "mechanism"), &[], rows)),
            quote(layer),
            quote(category)
        ));
        if hits.len() == limit {
            break;
        }
    }
    if hits.is_empty() && !ids.is_empty() {
        return Err(
            "The reference matches a card outside these filters. Clear the filters.".to_string(),
        );
    }
    Ok(Some(format!("[{}]", hits.join(","))))
}

pub fn search(args: &Value, rows: &[Value]) -> Result<String, String> {
    let raw = field(args, "query").trim();
    if raw.is_empty() {
        return Err("Missing search query".to_string());
    }
    let limit = integer(args, "limit", 10)?.clamp(1, 20) as usize;
    let layer = scope(args, "layer")?;
    let category = scope(args, "category")?;
    let want_layer = layer.trim();
    let want_category = category.trim();
    if let Some(found) = exact(raw, want_layer, want_category, limit, rows)? {
        return Ok(found);
    }
    let query = raw.to_lowercase();
    let mut layers = Vec::new();
    let mut categories = Vec::new();
    let (terms, labels) = words(&query);
    let mut frequency = vec![0usize; terms.len()];
    let mut matches = Vec::new();
    let mut in_scope = 0;
    for (i, row) in rows.iter().enumerate() {
        let card = boot(row);
        let item = score(i, card, &query, &terms);
        for (count, hit) in frequency.iter_mut().zip(&item.hits) {
            if *hit > 0.0 {
                *count += 1;
            }
        }
        let l = field(card, "sema_layer");
        let c = field(card, "sema_category");
        if !layers.contains(&l) {
            layers.push(l);
        }
        if !want_layer.is_empty() && !l.eq_ignore_ascii_case(want_layer) {
            continue;
        }
        if !categories.contains(&c) {
            categories.push(c);
        }
        if !want_category.is_empty() && !c.eq_ignore_ascii_case(want_category) {
            continue;
        }
        in_scope += 1;
        if !item.fields.is_empty() {
            matches.push(item);
        }
    }
    if in_scope == 0 && !want_layer.is_empty() && categories.is_empty() {
        layers.sort_unstable();
        return Ok(error(&format!(
            "Unknown layer '{}'. Layers: {}",
            layer,
            layers.join(", ")
        )));
    }
    if in_scope == 0 && !want_category.is_empty() {
        categories.sort_unstable();
        let location = if want_layer.is_empty() {
            String::new()
        } else {
            format!(" in layer '{}'", layer)
        };
        return Ok(error(&format!(
            "Unknown category '{}'{}. Categories: {}",
            category,
            location,
            categories.join(", ")
        )));
    }
    if matches.is_empty() {
        return Ok("[]".to_string());
    }
    let mut weights = Vec::new();
    let mut total = 0.0;
    for df in frequency {
        let w = (((rows.len() - df) as f64 + 0.5) / (df as f64 + 0.5) + 1.0).ln();
        total += w;
        weights.push(w);
    }
    for item in &mut matches {
        let mut sum = 0.0;
        for (weight, hit) in weights.iter().zip(&item.hits) {
            sum += weight * hit / total;
        }
        item.score = item.score.max(sum);
    }
    matches.sort_unstable_by(|a, b| {
        let a_name = field(boot(&rows[a.id]), "handle").eq_ignore_ascii_case(&query);
        let b_name = field(boot(&rows[b.id]), "handle").eq_ignore_ascii_case(&query);
        b_name
            .cmp(&a_name)
            .then(b.score.partial_cmp(&a.score).unwrap())
            .then(a.id.cmp(&b.id))
    });
    matches.truncate(limit);
    let g = graph(rows);
    let mut hits = Vec::new();
    for item in &matches {
        hits.push(result(item, &g, rows, &labels));
    }
    Ok(format!("[{}]", hits.join(",")))
}
