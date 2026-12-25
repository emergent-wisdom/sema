use crate::language::{Formula, Program, Term, Type};
use crate::{require, Result};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fmt;
#[derive(Clone, Copy, Debug, Deserialize, Serialize, PartialEq, Eq)]
#[serde(untagged)]
pub enum Value {
    Flag(bool),
    Number(u32),
}

#[derive(Default, Debug, Serialize)]
#[serde(transparent)]
pub struct Inputs(pub BTreeMap<String, Value>);
impl<'de> Deserialize<'de> for Inputs {
    fn deserialize<D: serde::Deserializer<'de>>(d: D) -> std::result::Result<Self, D::Error> {
        struct Object;
        impl<'de> serde::de::Visitor<'de> for Object {
            type Value = Inputs;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("object of bool and u32 inputs")
            }
            fn visit_map<M: serde::de::MapAccess<'de>>(
                self,
                mut map: M,
            ) -> std::result::Result<Inputs, M::Error> {
                let mut values = BTreeMap::new();
                while let Some(key) = map.next_key::<String>()? {
                    let value = map
                        .next_value::<Value>()
                        .map_err(|_| serde::de::Error::custom(format!("wrong type for {key}")))?;
                    if values.len() >= 32 || values.insert(key, value).is_some() {
                        return Err(serde::de::Error::custom("duplicate or excessive input"));
                    }
                }
                Ok(Inputs(values))
            }
        }
        d.deserialize_map(Object)
    }
}
#[derive(Debug, Serialize)]
pub(crate) struct Facts {
    pub numbers: Vec<Option<u32>>,
    pub flags: Vec<Option<bool>>,
}
impl Program {
    pub(crate) fn bind(&self, inputs: &Inputs) -> Result<(Facts, Vec<String>)> {
        let mut f = Facts {
            numbers: vec![None; self.inputs.len()],
            flags: vec![None; self.inputs.len()],
        };
        let mut missing = Vec::new();
        for (i, slot) in self.inputs.iter().enumerate() {
            match (slot.ty, inputs.0.get(&slot.name)) {
                (_, None) => missing.push(slot.name.clone()),
                (Type::U32, Some(Value::Number(n))) => f.numbers[i] = Some(*n),
                (Type::Bool, Some(Value::Flag(v))) => f.flags[i] = Some(*v),
                _ => return Err(format!("wrong type for {}", slot.name)),
            }
        }
        require(
            missing.len() + inputs.0.len() == self.inputs.len(),
            "unexpected input name",
        )?;
        Ok((f, missing))
    }
}
impl Term {
    fn read(&self, f: &Facts) -> Option<u128> {
        match self {
            Term::Slot { i } => f.numbers[*i].map(u128::from),
            Term::Lit { v } => Some(u128::from(*v)),
            // Compilation checks upper bounds for every intermediate value.
            Term::Plus { x, y } => Some(x.read(f)? + y.read(f)?),
            Term::Times { x, y } => Some(x.read(f)? * y.read(f)?),
            Term::Minus { x, y } => Some(x.read(f)?.saturating_sub(y.read(f)?)),
        }
    }
}
impl Formula {
    fn gate(x: &Formula, y: &Formula, f: &Facts, all: bool) -> Option<bool> {
        // A single false conjunct or true disjunct settles the result even
        // when the other input is missing. Never turn absence into "false".
        match (x.answer(f), y.answer(f)) {
            (Some(a), Some(b)) => Some(if all { a && b } else { a || b }),
            (Some(a), None) | (None, Some(a)) if a != all => Some(a),
            _ => None,
        }
    }
    pub fn answer(&self, f: &Facts) -> Option<bool> {
        match self {
            Formula::Flag { i } => f.flags[*i],
            Formula::Eq { x, y } => Some(x.read(f)? == y.read(f)?),
            Formula::Le { x, y } => Some(x.read(f)? <= y.read(f)?),
            Formula::Lt { x, y } => Some(x.read(f)? < y.read(f)?),
            Formula::Neg { x } => x.answer(f).map(|v| !v),
            Formula::Both { x, y } => Self::gate(x, y, f, true),
            Formula::Either { x, y } => Self::gate(x, y, f, false),
        }
    }
}

impl Program {
    pub fn evaluate(&self, inputs: &Inputs) -> Result<(Option<bool>, Vec<String>)> {
        let (facts, missing) = self.bind(inputs)?;
        Ok((self.root.answer(&facts), missing))
    }
}
