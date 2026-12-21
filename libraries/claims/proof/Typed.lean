import Lean.Data.Json
import Std

/-! Read-only Claims preview. A reported fact can be absent, true or false.
External identity, signature, unit and time checks precede this function.
Unknown, incomplete and contradictory inputs never turn into permission. -/
namespace Typed
open Lean

inductive Term where
  | slot (i : Nat)
  | lit (v : Nat)
  | plus (x y : Term)
  | minus (x y : Term)
  | times (x y : Term)
  deriving Repr, FromJson, ToJson

inductive Formula where
  | flag (i : Nat)
  | eq (x y : Term)
  | lt (x y : Term)
  | le (x y : Term)
  | neg (x : Formula)
  | both (x y : Formula)
  | either (x y : Formula)
  deriving Repr, FromJson, ToJson

structure Observations where
  numbers : Array (Option Nat)
  flags : Array (Option Bool)
  deriving FromJson, ToJson

structure Complete where
  number : Nat → Nat
  flag : Nat → Bool

def number (a : Observations) (i : Nat) : Option Nat := (a.numbers[i]?).join
def flag (a : Observations) (i : Nat) : Option Bool := (a.flags[i]?).join

/-- All supplied values agree with a total assignment. -/
def Extends (a : Observations) (c : Complete) : Prop :=
  (∀ i v, number a i = some v → v = c.number i) ∧ (∀ i v, flag a i = some v → v = c.flag i)

def numValue (c : Complete) : Term → Nat
  | .slot i => c.number i
  | .lit v => v
  | .plus x y => numValue c x + numValue c y
  | .minus x y => numValue c x - numValue c y
  | .times x y => numValue c x * numValue c y

def meaning (c : Complete) : Formula → Bool
  | .flag i => c.flag i
  | .eq x y => decide (numValue c x = numValue c y)
  | .lt x y => decide (numValue c x < numValue c y)
  | .le x y => decide (numValue c x ≤ numValue c y)
  | .neg x => !(meaning c x)
  | .both x y => meaning c x && meaning c y
  | .either x y => meaning c x || meaning c y

def liftTwo {α β : Type} (f : α → α → β) (x y : Option α) : Option β := do
  return f (← x) (← y)

def readValue (a : Observations) : Term → Option Nat
  | .slot i => number a i
  | .lit v => some v
  | .plus x y => liftTwo (· + ·) (readValue a x) (readValue a y)
  | .minus x y => liftTwo (· - ·) (readValue a x) (readValue a y)
  | .times x y => liftTwo (· * ·) (readValue a x) (readValue a y)

def conjunction : Option Bool → Option Bool → Option Bool
  | some false, _ | _, some false => some false
  | some true, some true => some true
  | _, _ => none

def disjunction : Option Bool → Option Bool → Option Bool
  | some true, _ | _, some true => some true
  | some false, some false => some false
  | _, _ => none

def readRule (a : Observations) : Formula → Option Bool
  | .flag i => flag a i
  | .eq x y => liftTwo (fun x y => decide (x = y)) (readValue a x) (readValue a y)
  | .lt x y => liftTwo (fun x y => decide (x < y)) (readValue a x) (readValue a y)
  | .le x y => liftTwo (fun x y => decide (x ≤ y)) (readValue a x) (readValue a y)
  | .neg x => (readRule a x).map Bool.not
  | .both x y => conjunction (readRule a x) (readRule a y)
  | .either x y => disjunction (readRule a x) (readRule a y)

def Consistent {α : Type} (x : Option α) (v : α) := ∀ w, x = some w → w = v

theorem lift_sound {α β : Type} (op : α → α → β) {x y : Option α} {u v : α}
    (l : Consistent x u) (r : Consistent y v) : Consistent (liftTwo op x y) (op u v) := by
  cases x <;> cases y <;> simp [Consistent,liftTwo] at * <;> simp [*]

theorem number_sound {a : Observations} {c : Complete} (e : Extends a c) (x : Term) :
    Consistent (readValue a x) (numValue c x) := by
  induction x with
  | slot i => exact e.1 i
  | lit _ => simp [Consistent, readValue, numValue]
  | plus _ _ l r => exact lift_sound (· + ·) l r
  | minus _ _ l r => exact lift_sound (· - ·) l r
  | times _ _ l r => exact lift_sound (· * ·) l r

theorem negation_sound {x : Option Bool} {v : Bool} (h : Consistent x v) :
    Consistent (x.map Bool.not) (!v) := by
  cases x <;> simp [Consistent] at * <;> simp [*]

theorem conjunction_sound {x y : Option Bool} {u v : Bool}
    (l : Consistent x u) (r : Consistent y v) :
    Consistent (conjunction x y) (u && v) := by
  rcases x with _ | (_|_) <;> rcases y with _ | (_|_) <;>
    simp [Consistent,conjunction] at * <;> simp [*]

theorem disjunction_sound {x y : Option Bool} {u v : Bool}
    (l : Consistent x u) (r : Consistent y v) :
    Consistent (disjunction x y) (u || v) := by
  rcases x with _ | (_|_) <;> rcases y with _ | (_|_) <;>
    simp [Consistent,disjunction] at * <;> simp [*]

/-- Every conclusive partial answer agrees with every completion preserving
the known facts. None deliberately makes no claim about which worlds exist. -/
theorem report_sound {a : Observations} {c : Complete} (e : Extends a c) (f : Formula) :
    Consistent (readRule a f) (meaning c f) := by
  induction f with
  | flag i => exact e.2 i
  | eq x y => exact lift_sound (fun a b => decide (a = b)) (number_sound e x) (number_sound e y)
  | lt x y => exact lift_sound (fun a b => decide (a < b)) (number_sound e x) (number_sound e y)
  | le x y => exact lift_sound (fun a b => decide (a ≤ b)) (number_sound e x) (number_sound e y)
  | neg _ ih => exact negation_sound ih
  | both _ _ l r => exact conjunction_sound l r
  | either _ _ l r => exact disjunction_sound l r

/-- All referenced slots are supplied, with the values in c. -/
def presentTerm (a : Observations) (c : Complete) : Term → Prop
  | .slot i => number a i = some (c.number i)
  | .lit _ => True
  | .plus x y | .minus x y | .times x y => presentTerm a c x ∧ presentTerm a c y

def present (a : Observations) (c : Complete) : Formula → Prop
  | .flag i => flag a i = some (c.flag i)
  | .eq x y | .lt x y | .le x y => presentTerm a c x ∧ presentTerm a c y
  | .neg x => present a c x
  | .both x y | .either x y => present a c x ∧ present a c y

theorem read_all_numbers (a : Observations) (c : Complete) (x : Term) (h : presentTerm a c x) :
    readValue a x = some (numValue c x) := by
  induction x with
  | slot i => exact h
  | lit v => rfl
  | plus x y l r | minus x y l r | times x y l r =>
    simp only [presentTerm] at h
    simp [readValue,numValue,l h.1,r h.2,liftTwo]

theorem complete_report (a : Observations) (c : Complete) (f : Formula) (h : present a c f) :
    readRule a f = some (meaning c f) := by
  induction f with
  | flag i => exact h
  | eq x y | lt x y | le x y =>
    simp only [present] at h
    simp [readRule,meaning,read_all_numbers a c x h.1,read_all_numbers a c y h.2,liftTwo]
  | neg x ih =>
    simp only [present] at h
    simp [readRule,meaning,ih h]
  | both x y l r | either x y l r =>
    simp only [present] at h
    simp only [readRule,meaning,l h.1,r h.2]
    cases meaning c x <;> cases meaning c y <;> rfl

end Typed
