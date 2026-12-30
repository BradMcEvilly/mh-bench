theorem f1a {X Y : Type} (f : X → Y) (g : Y → X)
    (h : ∀ t, g (f t) = t) (x y : X) (e : f x = f y) : x = y :=
  (h x).symm.trans ((congrArg g e).trans (h y))

theorem f1b {X Y : Type} (f : X → Y) (g : Y → X)
    (h : ∀ t, g (f t) = t) (x y : X) (e : f x = f y) : x = y := by
  have lifted : g (f x) = g (f y) := congrArg g e
  exact (h x).symm.trans (lifted.trans (h y))

theorem f2a {X : Type} (P Q : X → Prop)
    (h : ∃ x, P x) (k : ∀ x, P x → Q x) : ∃ x, P x ∧ Q x :=
  h.elim (fun x p => ⟨x, p, k x p⟩)

theorem f2b {X : Type} (P Q : X → Prop)
    (h : ∃ x, P x) (k : ∀ x, P x → Q x) : ∃ x, P x ∧ Q x := by
  obtain ⟨x, p⟩ := h
  have q : Q x := k x p
  exact ⟨x, p, q⟩

theorem f3a {X : Type} (s : Nat → X) (P : X → Prop)
    (b : P (s 0)) (k : ∀ n, P (s n) → P (s (n+1))) :
    ∀ n, P (s n) :=
  Nat.rec (motive := fun n => P (s n)) b k

theorem f3b {X : Type} (s : Nat → X) (P : X → Prop)
    (b : P (s 0)) (k : ∀ n, P (s n) → P (s (n+1))) :
    ∀ n, P (s n) := by
  intro n
  induction n with
  | zero => exact b
  | succ m ih => exact k m ih

theorem f4a {X : Type} (f g : X → X)
    (c : ∀ t, f (g t) = g (f t)) (x : X) (h : f x = x) :
    f (g x) = g x :=
  (c x).trans (congrArg g h)

theorem f4b {X : Type} (f g : X → X)
    (c : ∀ t, f (g t) = g (f t)) (x : X) (h : f x = x) :
    f (g x) = g x := by
  have step : g (f x) = g x := congrArg g h
  exact (c x).trans step

#print axioms f1a
#print axioms f1b
#print axioms f2a
#print axioms f2b
#print axioms f3a
#print axioms f3b
#print axioms f4a
#print axioms f4b
