import Typed
open Lean Typed

structure Request where
  root : Formula
  facts : Observations
  deriving FromJson

def check (input : String) : Except String String := do
  let r : Request ← fromJson? (← Json.parse input)
  pure (toJson (readRule r.facts r.root)).compress

def main : IO UInt32 := do
  let input ← IO.getStdin
  let output ← IO.getStdout
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match check line with
    | .error msg =>
        IO.eprintln ("invalid internal request: " ++ msg)
        return 2
    | .ok result =>
        output.putStrLn result
        output.flush
  return 0
