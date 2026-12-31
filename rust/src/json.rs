// Values retain number spellings and object member order. Callers constructing
// Num or Obj directly are responsible for number syntax and key uniqueness.
#[derive(Clone, Debug)]
pub enum Value {
    Null,
    Bool(bool),
    Num(String),
    Str(String),
    List(Vec<Value>),
    Obj(Vec<(String, Value)>),
}

impl Value {
    pub fn get(&self, key: &str) -> Option<&Value> {
        if let Value::Obj(fields) = self {
            for (name, value) in fields {
                if name.as_str() == key {
                    return Some(value);
                }
            }
        }
        None
    }

    pub fn text(&self) -> Option<&str> {
        match self {
            Value::Str(s) => Some(s.as_str()),
            _ => None,
        }
    }

    pub fn encode(&self) -> String {
        let mut out = String::new();
        self.write(&mut out);
        out
    }

    fn write(&self, out: &mut String) {
        match self {
            Value::Null => out.push_str("null"),
            Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
            Value::Num(n) => out.push_str(n.as_str()),
            Value::Str(s) => write_string(s.as_str(), out),
            Value::List(items) => {
                out.push('[');
                for (i, item) in items.iter().enumerate() {
                    if i != 0 {
                        out.push(',');
                    }
                    item.write(out);
                }
                out.push(']');
            }
            Value::Obj(fields) => {
                out.push('{');
                for (i, (name, value)) in fields.iter().enumerate() {
                    if i != 0 {
                        out.push(',');
                    }
                    write_string(name, out);
                    out.push(':');
                    value.write(out);
                }
                out.push('}');
            }
        }
    }
}

pub fn quote(text: &str) -> String {
    let mut out = String::new();
    write_string(text, &mut out);
    out
}

fn write_string(text: &str, out: &mut String) {
    out.push('"');
    for c in text.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\x08' => out.push_str("\\b"),
            '\x0c' => out.push_str("\\f"),
            _ => {
                if c < ' ' {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                } else {
                    out.push(c);
                }
            }
        }
    }
    out.push('"');
}

pub fn parse(text: &str) -> Option<Value> {
    let mut input = Parser { text, at: 0 };
    let value = input.value(0)?;
    input.space();
    if input.at == text.len() {
        Some(value)
    } else {
        None
    }
}

struct Parser<'a> {
    text: &'a str,
    at: usize,
}

impl<'a> Parser<'a> {
    // Raw NUL is never a token, escape or whitespace. The end check in
    // parse uses the actual byte offset so embedded NUL cannot truncate input.
    fn peek(&self) -> u8 {
        if self.at < self.text.len() {
            self.text.as_bytes()[self.at]
        } else {
            0
        }
    }

    fn eat(&mut self, byte: u8) -> bool {
        if self.peek() != byte {
            return false;
        }
        self.at += 1;
        true
    }

    fn space(&mut self) {
        while self.eat(b' ') || self.eat(b'\n') || self.eat(b'\r') || self.eat(b'\t') {}
    }

    fn value(&mut self, depth: usize) -> Option<Value> {
        self.space();
        match self.peek() {
            b'"' => Some(Value::Str(self.string()?)),
            b'n' => self.literal("null", Value::Null),
            b't' => self.literal("true", Value::Bool(true)),
            b'f' => self.literal("false", Value::Bool(false)),
            b'[' => {
                if depth >= 64 {
                    return None;
                }
                self.at += 1;
                self.space();
                let mut items = Vec::new();
                if !self.eat(b']') {
                    loop {
                        items.push(self.value(depth + 1)?);
                        self.space();
                        if self.eat(b']') {
                            break;
                        }
                        if !self.eat(b',') {
                            return None;
                        }
                    }
                }
                Some(Value::List(items))
            }
            b'{' => {
                if depth >= 64 {
                    return None;
                }
                self.at += 1;
                self.space();
                let mut fields: Vec<(String, Value)> = Vec::new();
                if !self.eat(b'}') {
                    loop {
                        self.space();
                        let name = self.string()?;
                        // Compare decoded names so escape aliases also collide.
                        for (seen, _) in &fields {
                            if seen.as_str() == name.as_str() {
                                return None;
                            }
                        }
                        self.space();
                        if !self.eat(b':') {
                            return None;
                        }
                        fields.push((name, self.value(depth + 1)?));
                        self.space();
                        if self.eat(b'}') {
                            break;
                        }
                        if !self.eat(b',') {
                            return None;
                        }
                    }
                }
                Some(Value::Obj(fields))
            }
            _ => self.number(),
        }
    }

    fn literal(&mut self, word: &str, value: Value) -> Option<Value> {
        for byte in word.as_bytes() {
            if !self.eat(*byte) {
                return None;
            }
        }
        Some(value)
    }

    fn digits(&mut self) -> bool {
        let start = self.at;
        while self.peek() >= b'0' && self.peek() <= b'9' {
            self.at += 1;
        }
        self.at != start
    }

    fn number(&mut self) -> Option<Value> {
        let start = self.at;
        self.eat(b'-');
        if !self.eat(b'0') && !self.digits() {
            return None;
        }
        if self.eat(b'.') && !self.digits() {
            return None;
        }
        if self.eat(b'e') || self.eat(b'E') {
            if !self.eat(b'-') {
                self.eat(b'+');
            }
            if !self.digits() {
                return None;
            }
        }
        Some(Value::Num(String::from(&self.text[start..self.at])))
    }

    fn string(&mut self) -> Option<String> {
        if !self.eat(b'"') {
            return None;
        }
        let mut out = String::new();
        loop {
            let start = self.at;
            // Delimiters and controls are ASCII, so both slice endpoints are
            // UTF-8 boundaries even if a run includes multibyte characters.
            while self.peek() >= 32 && self.peek() != b'"' && self.peek() != b'\\' {
                self.at += 1;
            }
            out.push_str(&self.text[start..self.at]);
            if self.eat(b'"') {
                return Some(out);
            }
            if !self.eat(b'\\') {
                return None;
            }
            let escape = self.peek();
            if escape == 0 {
                return None;
            }
            self.at += 1;
            out.push(match escape {
                b'"' => '"',
                b'\\' => '\\',
                b'/' => '/',
                b'b' => '\x08',
                b'f' => '\x0c',
                b'n' => '\n',
                b'r' => '\r',
                b't' => '\t',
                b'u' => self.unicode()?,
                _ => return None,
            });
        }
    }

    fn unicode(&mut self) -> Option<char> {
        let first = self.hex4()?;
        if (0xd800..=0xdbff).contains(&first) {
            if !self.eat(b'\\') || !self.eat(b'u') {
                return None;
            }
            let second = self.hex4()?;
            if !(0xdc00..=0xdfff).contains(&second) {
                return None;
            }
            return char::from_u32(0x10000 + (first - 0xd800) * 1024 + (second - 0xdc00));
        }
        // from_u32 also rejects an unpaired low surrogate.
        char::from_u32(first)
    }

    fn hex4(&mut self) -> Option<u32> {
        let mut code = 0u32;
        for _ in 0..4 {
            let digit = match self.peek() {
                b'0'..=b'9' => self.peek() - b'0',
                b'a'..=b'f' => self.peek() - b'a' + 10,
                b'A'..=b'F' => self.peek() - b'A' + 10,
                _ => return None,
            };
            code = code * 16 + digit as u32;
            self.at += 1;
        }
        Some(code)
    }
}
