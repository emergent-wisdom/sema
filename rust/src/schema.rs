// Instance checks for the Draft 7 subset accepted by author::schema_ok.
// Format (including date-time), title, description and default are annotations.
// All paths are rooted at the supplied instance.
use crate::json::{quote, Value};

// Compare JSON decimal tokens without rounding them to binary64. For a nonzero
// magnitude, order gives the position of the decimal point relative to the
// first significant digit. Thus 12.30 and 123e-1 both yield (2, "123").
struct Decimal {
    sign: i8,
    order: i64,
    digits: String,
}

fn decimal(token: &str, path: &str) -> Result<Decimal, String> {
    // The JSON parser already checked the number grammar. Bound the exponent
    // and token length so computing the decimal position fits in i64.
    if token.len() > u32::MAX as usize {
        return Err(format!("{} number too long", path));
    }
    let mag = token.strip_prefix('-').unwrap_or(token);
    let (mantissa, exponent) = match mag.split_once('e').or_else(|| mag.split_once('E')) {
        Some((m, e)) => {
            let n = e
                .parse::<i32>()
                .map_err(|_| format!("{} unsupported number exponent", path))?;
            (m, n as i64)
        }
        None => (mag, 0),
    };
    let (whole, fraction) = mantissa.split_once('.').unwrap_or((mantissa, ""));
    let mut raw = whole.to_string();
    raw.push_str(fraction);
    let significant = raw.as_str().trim_start_matches('0');
    let digits = significant.trim_end_matches('0').to_string();
    let sign = if digits.is_empty() {
        0
    } else if token.starts_with('-') {
        -1
    } else {
        1
    };
    let order = exponent + significant.len() as i64 - fraction.len() as i64;
    Ok(Decimal {
        sign,
        order,
        digits,
    })
}

fn compare(a: &Decimal, b: &Decimal) -> i8 {
    if a.sign != b.sign {
        return if a.sign < b.sign { -1 } else { 1 };
    }
    if a.sign == 0 || (a.order == b.order && a.digits == b.digits) {
        return 0;
    }
    if a.order > b.order || (a.order == b.order && a.digits.as_str() > b.digits.as_str()) {
        a.sign
    } else {
        -a.sign
    }
}

// A comparison key for JSON equality. The derived order is used only to
// detect duplicates in a set. Numeric bounds still use decimal comparison.
#[derive(Eq, PartialEq, Ord, PartialOrd)]
enum Key<'a> {
    Null,
    Boolean(bool),
    Text(&'a str),
    Number(i8, i64, String),
    Array(Vec<Key<'a>>),
    Object(std::collections::BTreeMap<&'a str, Key<'a>>),
}

fn key<'a>(value: &'a Value, path: &str) -> Result<Key<'a>, String> {
    Ok(match value {
        Value::Null => Key::Null,
        Value::Bool(v) => Key::Boolean(*v),
        Value::Str(s) => Key::Text(s),
        Value::Num(token) => {
            let n = decimal(token, path)?;
            Key::Number(n.sign, if n.sign == 0 { 0 } else { n.order }, n.digits)
        }
        Value::List(items) => Key::Array(
            items
                .iter()
                .map(|v| key(v, path))
                .collect::<Result<_, _>>()?,
        ),
        Value::Obj(fields) => Key::Object(
            fields
                .iter()
                .map(|(k, v)| Ok((k.as_str(), key(v, path)?)))
                .collect::<Result<_, String>>()?,
        ),
    })
}

pub fn unique(items: &[Value]) -> bool {
    let mut seen = std::collections::BTreeSet::new();
    items
        .iter()
        .all(|v| key(v, "$").is_ok_and(|k| seen.insert(k)))
}

// A numeric limit is an unsupported input, not a failed predicate that
// could turn into a success inside "not" or the second branch of "oneOf".
pub fn supported(value: &Value) -> bool {
    match value {
        Value::Num(n) => decimal(n, "$").is_ok(),
        Value::List(items) => items.iter().all(supported),
        Value::Obj(fields) => fields.iter().all(|(_, v)| supported(v)),
        _ => true,
    }
}

fn require_fields(value: &Value, required: &[Value], path: &str) -> Result<(), String> {
    for field in required {
        let name = field.text().ok_or("Malformed required list")?;
        if value.get(name).is_none() {
            return Err(format!("{}[{}] is required", path, quote(name)));
        }
    }
    Ok(())
}

fn length(schema: &Value, size: usize, low: &str, high: &str, path: &str) -> Result<(), String> {
    for key in [low, high] {
        if let Some(Value::Num(n)) = schema.get(key) {
            let order = compare(&decimal(&size.to_string(), path)?, &decimal(n, path)?);
            if (key == low && order < 0) || (key == high && order > 0) {
                return Err(format!("{} violates {} {} (got {})", path, key, n, size));
            }
        }
    }
    Ok(())
}

fn check(schema: &Value, value: &Value, path: &str) -> Result<(), String> {
    // Boolean subschemas can also forbid a named field in a branch.
    if let Value::Bool(allowed) = schema {
        return if *allowed {
            Ok(())
        } else {
            Err(format!("{} is forbidden", path))
        };
    }
    let kind = schema.get("type").and_then(|v| v.text()).unwrap_or("");
    let matches_type = match kind {
        "" => true,
        "null" => matches!(value, Value::Null),
        "boolean" => matches!(value, Value::Bool(_)),
        "string" => matches!(value, Value::Str(_)),
        "object" => matches!(value, Value::Obj(_)),
        "array" => matches!(value, Value::List(_)),
        "number" | "integer" => matches!(value, Value::Num(_)),
        _ => false,
    };
    if !matches_type {
        return Err(format!("{} expected {}", path, kind));
    }
    if let Some(constant) = schema.get("const") {
        if key(value, path)? != key(constant, path)? {
            return Err(format!("{} differs from const", path));
        }
    }
    if let Some(Value::List(options)) = schema.get("enum") {
        let needle = key(value, path)?;
        let mut found = false;
        for option in options {
            if needle == key(option, path)? {
                found = true;
                break;
            }
        }
        if !found {
            return Err(format!("{} is outside the enum", path));
        }
    }

    if let Some(negative) = schema.get("not") {
        if check(negative, value, path).is_ok() {
            return Err(format!("{} matches a forbidden schema", path));
        }
    }
    if let Some(Value::List(branches)) = schema.get("anyOf") {
        if !branches.iter().any(|b| check(b, value, path).is_ok()) {
            return Err(format!("{} matches no anyOf branch", path));
        }
    }
    if let Some(Value::List(branches)) = schema.get("oneOf") {
        if branches
            .iter()
            .filter(|b| check(b, value, path).is_ok())
            .take(2)
            .count()
            != 1
        {
            return Err(format!("{} must match exactly one oneOf branch", path));
        }
    }

    // Each remaining keyword constrains only instances of its own type.
    match value {
        Value::Obj(fields) => {
            length(schema, fields.len(), "minProperties", "maxProperties", path)?;
            if let Some(Value::List(required)) = schema.get("required") {
                require_fields(value, required, path)?;
            }
            if let Some(Value::Obj(deps)) = schema.get("dependencies") {
                for (field, rule) in deps {
                    if value.get(field).is_some() {
                        let Value::List(required) = rule else {
                            return Err("Malformed property dependency".into());
                        };
                        require_fields(value, required, path)?;
                    }
                }
            }
            let names = schema.get("propertyNames");
            let properties = schema.get("properties");
            let extra = schema.get("additionalProperties");
            for (name, item) in fields {
                if let Some(child) = names {
                    check(
                        child,
                        &Value::Str(name.clone()),
                        &format!("{} key {}", path, quote(name)),
                    )?;
                }
                let rule = properties.and_then(|props| props.get(name)).or(extra);
                if let Some(child) = rule {
                    check(child, item, &format!("{}[{}]", path, quote(name)))?;
                }
            }
        }
        Value::List(items) => {
            length(schema, items.len(), "minItems", "maxItems", path)?;
            if matches!(schema.get("uniqueItems"), Some(Value::Bool(true))) && !unique(items) {
                return Err(format!("{} has duplicate items", path));
            }
            if let Some(child) = schema.get("items") {
                for (i, item) in items.iter().enumerate() {
                    check(child, item, &format!("{}[{}]", path, i))?;
                }
            }
        }
        Value::Str(s) => {
            // Match Python Draft7Validator's Unicode \S semantics, including
            // the four ASCII information separators Python treats as space.
            if schema.get("pattern").is_some()
                && s.chars()
                    .all(|c| c.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&c))
            {
                return Err(format!("{} requires a non-whitespace character", path));
            }
            length(schema, s.chars().count(), "minLength", "maxLength", path)?;
        }
        Value::Num(token) => {
            let n = decimal(token, path)?;
            if kind == "integer" && n.sign != 0 && n.order < n.digits.len() as i64 {
                return Err(format!("{} expected integer", path));
            }
            for key in ["minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum"] {
                if let Some(Value::Num(bound)) = schema.get(key) {
                    let order = compare(&n, &decimal(bound, path)?);
                    if (key == "minimum" && order < 0)
                        || (key == "maximum" && order > 0)
                        || (key == "exclusiveMinimum" && order <= 0)
                        || (key == "exclusiveMaximum" && order >= 0)
                    {
                        return Err(format!("{} violates {} {}", path, key, bound));
                    }
                }
            }
        }
        Value::Null | Value::Bool(_) => {}
    }
    Ok(())
}

pub fn payload(card: &Value, instance: &Value) -> crate::Answer {
    let schema = card
        .get("data_schema")
        .ok_or("This card has no data_schema")?;
    if !crate::author::schema_ok(schema) {
        return Err("Unsupported or malformed data_schema".to_string());
    }
    if !supported(instance) {
        return Ok(r#"{"valid":false,"reason":"Unsupported numeric representation"}"#.into());
    }
    match check(schema, instance, "$") {
        Ok(()) => Ok("{\"valid\":true}".to_string()),
        Err(reason) => Ok(format!("{{\"valid\":false,\"reason\":{}}}", quote(&reason))),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::json::parse;

    fn valid(schema: &str, value: &str) -> bool {
        let card = parse(&format!(r#"{{"data_schema":{schema}}}"#)).unwrap();
        let reply = payload(&card, &parse(value).unwrap()).unwrap();
        matches!(parse(&reply).unwrap().get("valid"), Some(Value::Bool(true)))
    }

    #[test]
    fn rejects_unknown_patterns_and_malformed_subschemas_even_in_unused_branches() {
        for schema in [
            r#"{"pattern":"^a"}"#,
            r#"{"dependentRequired":{"x":["y"]}}"#,
            r#"{"dependencies":{"x":[1]}}"#,
            r#"{"dependencies":{"x":["y","y"]}}"#,
            r#"{"anyOf":[]}"#,
            r#"{"oneOf":[true,{"type":"unknown"}]}"#,
            r#"{"properties":{"x":2}}"#,
            r#"{"propertyNames":null}"#,
            r#"{"uniqueItems":"yes"}"#,
            r#"{"minProperties":-1}"#,
            r#"{"exclusiveMinimum":false}"#,
            r#"{"enum":[1,1.0]}"#,
            r#"{"const":"Re\u0301gle\u0301"}"#,
            r#"{"enum":[{"status":"on  hold"}]}"#,
            r#"{"properties":{"status ":true}}"#,
            r#"{"required":["\tstatus"]}"#,
            r#"{"not":{"const":1e9999999999}}"#,
            r#"{"default":"on  hold"}"#,
            r#"{"const":{"description":"on  hold"}}"#,
            r#"{"dependencies":{"status ":["reason"]}}"#,
            r#"{"dependencies":{"status":["reason "]}}"#,
            r#"{"format":"date "}"#,
        ] {
            assert!(
                !crate::author::schema_ok(&parse(schema).unwrap()),
                "{schema}"
            );
        }
    }

    #[test]
    fn notes_inside_a_schema_may_use_line_breaks() {
        let note = r#""Assigned by the shop.\nNever  reused, not even for Re\u0301gle\u0301.""#;
        let one = format!(r#"{{"type":"string","title":{note},"description":{note}}}"#);
        let schema = format!(
            r#"{{"description":{note},"properties":{{"description":{one},"const":{one}}},"items":{one}}}"#
        );
        assert!(crate::author::schema_ok(&parse(&schema).unwrap()));
        assert!(valid(&schema, r#"{"description":"a  b","const":"c"}"#));
        assert!(!valid(&schema, r#"{"description":1}"#));
    }

    #[test]
    fn canonical_schema_keeps_payload_strings_exact() {
        let schema = r#"{"const":"Réglé"}"#;
        assert!(valid(schema, r#""Réglé""#));
        assert!(!valid(schema, r#""Re\u0301gle\u0301""#));
        assert!(!valid(schema, r#""Réglé ""#));
    }

    #[test]
    fn exactly_one_branch_is_stricter_than_any_and_negation_cannot_hide_numeric_errors() {
        let one = r#"{"oneOf":[{"type":"integer"},{"type":"number"}]}"#;
        assert!(valid(one, "0.5"));
        assert!(!valid(one, "1.0"));
        assert!(!valid(one, "false"));
        assert!(valid(&one.replace("oneOf", "anyOf"), "1.0"));
        assert!(!valid(r#"{"not":{"const":1}}"#, "1e9999999999"));
        assert!(!valid(r#"{"not":{"enum":[null,"",[],{}]}}"#, "[]"));
        assert!(valid(r#"{"not":{"enum":[null,"",[],{}]}}"#, "0"));
    }

    #[test]
    fn uniqueness_uses_json_value_equality_and_exact_decimals() {
        let distinct = r#"{"uniqueItems":true}"#;
        assert!(!valid(
            distinct,
            r#"[{"a":1,"b":[0]},{"b":[-0.00],"a":10e-1}]"#
        ));
        assert!(valid(distinct, r#"[true,1,"1",false,0,{},[],null]"#));
        assert!(valid(distinct, "[9007199254740992,9007199254740993]"));
        assert!(valid(r#"{"uniqueItems":false}"#, "[1,1]"));
    }

    #[test]
    fn draft_seven_dependencies_and_nested_object_constraints() {
        let schema = r#"{"minProperties":1,"maxProperties":2,"propertyNames":{"pattern":"\\S"},"dependencies":{"metric":["limit"]},"properties":{"limit":{"exclusiveMinimum":0,"exclusiveMaximum":1},"denied":false}}"#;
        for value in [r#"{"metric":null,"limit":0.5}"#, r#"{"other":false}"#] {
            assert!(valid(schema, value), "{value}");
        }
        for value in [
            "{}",
            r#"{"metric":false}"#,
            r#"{"limit":0}"#,
            r#"{"limit":1}"#,
            r#"{"denied":null}"#,
            r#"{"\t\u001c\u00a0":true}"#,
            r#"{"a":1,"b":2,"c":3}"#,
        ] {
            assert!(!valid(schema, value), "{value}");
        }
    }
}
