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

// Const and enum use numeric value equality, ordered arrays and unordered
// object members. The JSON reader has already rejected duplicate names.
fn equal(a: &Value, b: &Value, path: &str) -> Result<bool, String> {
    match (a, b) {
        (Value::Null, Value::Null) => Ok(true),
        (Value::Bool(x), Value::Bool(y)) => Ok(x == y),
        (Value::Str(x), Value::Str(y)) => Ok(x == y),
        (Value::Num(x), Value::Num(y)) => Ok(compare(&decimal(x, path)?, &decimal(y, path)?) == 0),
        (Value::List(xs), Value::List(ys)) => {
            if xs.len() != ys.len() {
                return Ok(false);
            }
            for i in 0..xs.len() {
                if !equal(&xs[i], &ys[i], path)? {
                    return Ok(false);
                }
            }
            Ok(true)
        }
        (Value::Obj(xs), Value::Obj(ys)) => {
            if xs.len() != ys.len() {
                return Ok(false);
            }
            for (name, value) in xs {
                let Some(other) = b.get(name) else {
                    return Ok(false);
                };
                if !equal(value, other, path)? {
                    return Ok(false);
                }
            }
            Ok(true)
        }
        _ => Ok(false),
    }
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
    // Boolean schemas occur in items and additionalProperties.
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
        if !equal(value, constant, path)? {
            return Err(format!("{} differs from const", path));
        }
    }
    if let Some(Value::List(options)) = schema.get("enum") {
        let mut found = false;
        for option in options {
            if equal(value, option, path)? {
                found = true;
                break;
            }
        }
        if !found {
            return Err(format!("{} is outside the enum", path));
        }
    }

    // Each remaining keyword constrains only instances of its own type.
    match value {
        Value::Obj(fields) => {
            if let Some(Value::List(required)) = schema.get("required") {
                for key in required {
                    let name = key.text().ok_or("Malformed required list")?;
                    if value.get(name).is_none() {
                        return Err(format!("{}[{}] is required", path, quote(name)));
                    }
                }
            }
            let properties = schema.get("properties");
            let extra = schema.get("additionalProperties");
            for (name, item) in fields {
                let rule = properties.and_then(|props| props.get(name)).or(extra);
                if let Some(child) = rule {
                    check(child, item, &format!("{}[{}]", path, quote(name)))?;
                }
            }
        }
        Value::List(items) => {
            length(schema, items.len(), "minItems", "maxItems", path)?;
            if let Some(child) = schema.get("items") {
                for (i, item) in items.iter().enumerate() {
                    check(child, item, &format!("{}[{}]", path, i))?;
                }
            }
        }
        Value::Str(s) => {
            length(schema, s.chars().count(), "minLength", "maxLength", path)?;
        }
        Value::Num(token) => {
            let n = decimal(token, path)?;
            if kind == "integer" && n.sign != 0 && n.order < n.digits.len() as i64 {
                return Err(format!("{} expected integer", path));
            }
            for key in ["minimum", "maximum"] {
                if let Some(Value::Num(bound)) = schema.get(key) {
                    let order = compare(&n, &decimal(bound, path)?);
                    if (key == "minimum" && order < 0) || (key == "maximum" && order > 0) {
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
    match check(schema, instance, "$") {
        Ok(()) => Ok("{\"valid\":true}".to_string()),
        Err(reason) => Ok(format!("{{\"valid\":false,\"reason\":{}}}", quote(&reason))),
    }
}
