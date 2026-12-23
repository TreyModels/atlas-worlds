import Lean

namespace Guangzhou.Socioeconomic

/-- Counts refer to one school and cohort. Beds and boarders share a census instant. -/
structure SchoolCohort where
  candidates : Nat
  seats : Nat
  admitted : Nat
  enrolled : Nat
  graduates : Nat
  beds : Nat
  boarders : Nat

def SchoolCohort.Valid (s : SchoolCohort) : Prop :=
  s.admitted ≤ s.candidates ∧ s.admitted ≤ s.seats ∧
    s.enrolled ≤ s.admitted ∧ s.graduates ≤ s.enrolled ∧
    s.boarders ≤ s.enrolled ∧ s.boarders ≤ s.beds

theorem graduates_le_seats (s : SchoolCohort) (h : s.Valid) :
    s.graduates ≤ s.seats := by
  unfold SchoolCohort.Valid at h
  omega

theorem boarders_le_capacity (s : SchoolCohort) (h : s.Valid) :
    s.boarders ≤ min s.admitted s.beds := by
  unfold SchoolCohort.Valid at h
  omega

/-- One primary outcome per graduate at a specified observation date.
    Geography refers to job location. Unknown includes missing records. -/
structure GraduateOutcomes where
  workingInGuangzhou : Nat
  workingOutside : Nat
  seekingWork : Nat
  furtherStudy : Nat
  other : Nat
  unknown : Nat

def GraduateOutcomes.total (o : GraduateOutcomes) : Nat :=
  o.workingInGuangzhou + o.workingOutside + o.seekingWork +
    o.furtherStudy + o.other + o.unknown

theorem graduate_job_bounds (s : SchoolCohort) (o : GraduateOutcomes)
    (schoolValid : s.Valid) (cohortAccounted : o.total = s.graduates)
    (actualJobs : Nat) (lower : o.workingInGuangzhou ≤ actualJobs)
    (upper : actualJobs ≤ o.workingInGuangzhou + o.unknown) :
    o.workingInGuangzhou ≤ actualJobs ∧
      actualJobs ≤ o.workingInGuangzhou + o.unknown ∧ actualJobs ≤ s.seats := by
  have seatBound := graduates_le_seats s schoolValid
  unfold GraduateOutcomes.total at cohortAccounted
  omega

/-- Migration or transfers between Guangzhou and its exterior over one period.
    Use a closed two-region accounting boundary and model births and deaths separately. -/
structure BoundaryMovement where
  insideBefore : Nat
  outsideBefore : Nat
  inward : Nat
  outward : Nat

def BoundaryMovement.Valid (m : BoundaryMovement) : Prop :=
  m.inward ≤ m.outsideBefore ∧ m.outward ≤ m.insideBefore

def BoundaryMovement.insideAfter (m : BoundaryMovement) : Nat :=
  m.insideBefore - m.outward + m.inward

def BoundaryMovement.outsideAfter (m : BoundaryMovement) : Nat :=
  m.outsideBefore - m.inward + m.outward

theorem boundary_movement_conserves_people (m : BoundaryMovement) (h : m.Valid) :
    m.insideAfter + m.outsideAfter = m.insideBefore + m.outsideBefore := by
  unfold BoundaryMovement.Valid at h
  unfold BoundaryMovement.insideAfter BoundaryMovement.outsideAfter
  omega

/-- Counts for one occupation, geography and hiring period.
    External workers can fill the same vacancies as local graduates. -/
structure HiringMarket where
  localApplicants : Nat
  externalApplicants : Nat
  vacancies : Nat
  localHires : Nat
  externalHires : Nat

def HiringMarket.Valid (m : HiringMarket) : Prop :=
  m.localHires ≤ m.localApplicants ∧ m.externalHires ≤ m.externalApplicants ∧
    m.localHires + m.externalHires ≤ m.vacancies

theorem vacancy_bound_with_external_hires (m : HiringMarket) (h : m.Valid) :
    m.localHires ≤ m.vacancies - m.externalHires := by
  unfold HiringMarket.Valid at h
  omega

/-- One route and service interval. Capacity and movements use passenger trips. -/
structure RouteUse where
  capacity : Nat
  studentTrips : Nat
  workerTrips : Nat
  otherTrips : Nat

def RouteUse.Valid (r : RouteUse) : Prop :=
  r.studentTrips + r.workerTrips + r.otherTrips ≤ r.capacity

theorem shared_route_bound (r : RouteUse) (h : r.Valid) :
    r.studentTrips ≤ r.capacity - (r.workerTrips + r.otherTrips) := by
  unfold RouteUse.Valid at h
  omega

/-- One education budget period, in a fixed currency unit.
    Record each usable transfer once and exclude restricted funds. -/
structure EducationBudget where
  openingCash : Nat
  localRevenue : Nat
  provincialTransfer : Nat
  nationalTransfer : Nat
  operations : Nat
  otherCommitted : Nat
  capital : Nat

def EducationBudget.resources (b : EducationBudget) : Nat :=
  b.openingCash + b.localRevenue + b.provincialTransfer + b.nationalTransfer

def EducationBudget.Valid (b : EducationBudget) : Prop :=
  b.operations + b.otherCommitted + b.capital ≤ b.resources

theorem capital_bound_after_commitments (b : EducationBudget) (h : b.Valid) :
    b.capital ≤ b.resources - (b.operations + b.otherCommitted) := by
  unfold EducationBudget.Valid at h
  omega

inductive Jurisdiction where
  | municipal | provincial | national

/-- Eligibility requirements are supplied for a scenario and evaluated at a date.
    The active interval includes the start and excludes the end. -/
structure EligibilityRule (Person : Type) where
  jurisdiction : Jurisdiction
  starts : Nat
  ends : Nat
  applies : Person → Prop
  qualifies : Person → Prop

def Eligible {Person : Type} (rules : List (EligibilityRule Person))
    (date : Nat) (person : Person) : Prop :=
  ∀ rule ∈ rules, rule.starts ≤ date → date < rule.ends →
    rule.applies person → rule.qualifies person

theorem additional_rule_cannot_expand_eligibility {Person : Type}
    (rules : List (EligibilityRule Person)) (rule : EligibilityRule Person)
    (date : Nat) (person : Person) (h : Eligible (rule :: rules) date person) :
    Eligible rules date person := by
  intro existing membership started unexpired applies
  exact h existing (List.mem_cons_of_mem _ membership) started unexpired applies

#print axioms graduates_le_seats
#print axioms boarders_le_capacity
#print axioms graduate_job_bounds
#print axioms boundary_movement_conserves_people
#print axioms vacancy_bound_with_external_hires
#print axioms shared_route_bound
#print axioms capital_bound_after_commitments
#print axioms additional_rule_cannot_expand_eligibility

end Guangzhou.Socioeconomic
