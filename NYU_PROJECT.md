# Simulacra NYU

### Test a campus decision on a simulated student body before real students live with it.

> **Simulacra NYU** is a decision-foresight platform for New York University. Staff, administrators and student government describe a proposed decision (a tuition change, a housing rule, a new attendance policy, a cut to counselling hours). The platform runs it through a simulated, diverse NYU student community of AI agents and shows **who is affected, how strongly, how the reaction spreads, and what it does to affordability, wellbeing, belonging and retention**, before the decision is final.

| | |
|---|---|
| **Status** | Design complete, MVP in progress |
| **Base project** | Fork of [vanshm2703/Simulacra](https://github.com/vanshm2703/Simulacra) (YHack 2026 economic policy simulator) |
| **Repository** | [Akshay-Yadav2/Simulacra-NYU](https://github.com/Akshay-Yadav2/Simulacra-NYU) |
| **Primary SDG** | SDG 4: Quality Education (targets 4.3, 4.5) |
| **Mechanism SDG** | SDG 16: Peace, Justice & Strong Institutions (targets 16.6, 16.7) |
| **Supporting SDGs** | SDG 10: Reduced Inequalities · SDG 3: Good Health & Well-being · SDG 11: Sustainable Cities & Communities |

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [The problem](#2-the-problem)
3. [SDG alignment](#3-sdg-alignment)
4. [Goals and non-goals](#4-goals-and-non-goals)
5. [Users and stakeholders](#5-users-and-stakeholders)
6. [Example decision scenarios](#6-example-decision-scenarios)
7. [Product features](#7-product-features)
8. [End-to-end user journey](#8-end-to-end-user-journey)
9. [System architecture](#9-system-architecture)
10. [Simulation engine](#10-simulation-engine)
11. [Campus wellbeing metrics](#11-campus-wellbeing-metrics)
12. [Data model](#12-data-model)
13. [API specification](#13-api-specification)
14. [Frontend](#14-frontend)
15. [Data sources and calibration](#15-data-sources-and-calibration)
16. [Privacy, ethics and compliance](#16-privacy-ethics-and-compliance)
17. [Validation and evaluation](#17-validation-and-evaluation)
18. [Security](#18-security)
19. [Infrastructure and deployment](#19-infrastructure-and-deployment)
20. [Observability](#20-observability)
21. [Testing strategy](#21-testing-strategy)
22. [Repository change map](#22-repository-change-map)
23. [Roadmap](#23-roadmap)
24. [Team and roles](#24-team-and-roles)
25. [Risks and mitigations](#25-risks-and-mitigations)
26. [Success metrics](#26-success-metrics)
27. [Local development setup](#27-local-development-setup)
28. [Glossary](#28-glossary)
29. [References and credits](#29-references-and-credits)

---

## 1. Executive summary

Universities make hundreds of decisions every year that change students' daily lives: what housing costs, when the dining hall closes, how financial aid is calculated, whether lectures are recorded, how many counsellors are on call, what international students are told about travel and work. These decisions are made by well-intentioned staff with good aggregate data, but they rarely have a way to see **how a decision lands on different kinds of students** until after it takes effect. By then the feedback arrives as complaints, petitions, lower grades, leaves of absence, or students quietly transferring out.

Simulacra NYU closes that gap. It takes the open-source Simulacra engine, which already simulates how a population of AI agents with memory, relationships and opinions reacts to a policy over time, and rebuilds it around an NYU campus:

- **Agents become NYU students and staff**: international students on F-1 visas, first-generation students, commuters from the outer boroughs, graduate teaching assistants, student athletes, students registered with disability services, transfer students, resident assistants, faculty, and administrators.
- **The city becomes a campus**: residence halls, Bobst-style library, dining halls, classrooms, the student centre, the wellness centre, the subway.
- **Economic indicators become campus wellbeing indicators**: financial stress, academic risk, wellbeing, belonging, trust in administration, and intent to leave.
- **The output becomes a decision brief**: an equity impact report showing which student groups are hurt or helped, the strongest objections, the reactions that spread fastest, and suggested mitigations, which a decision-maker can attach to a proposal.

The tool is explicitly a **foresight and consultation aid**, not a predictor and not a replacement for asking students. It helps staff ask better questions earlier and helps student representatives argue from evidence.

---

## 2. The problem

### 2.1 Context

NYU is a large, decentralised university with many schools, a campus spread across Manhattan and Brooklyn, global sites, a very large international student population, and a high cost of living in New York City. Decisions are made at many levels: central administration, individual schools, Student Affairs, Housing, Dining, the Office of Global Services, the Registrar, IT and departments.

### 2.2 Who decides vs. who is affected

| Decision-makers | Affected groups |
|---|---|
| Central administration and finance | All students, especially low-income and self-funded |
| Housing and residential life | First-years, international students, students without NYC family |
| Dining services | Students on meal plans, students with dietary or religious needs |
| Registrar and academic affairs | Working students, commuters, students with caregiving duties |
| Office of Global Services | F-1 / J-1 students whose legal status depends on compliance |
| Student wellness and counselling | Students in crisis, students from groups that under-use services |
| Schools and departments | Majors, graduate TAs, adjuncts' students |

### 2.3 What goes wrong today

1. **Averages hide disparities.** A 4% housing increase is "modest" on average and decisive for a student already at the limit of their aid package.
2. **Consultation happens late.** Surveys and town halls usually happen after the proposal is mostly decided, and the students most affected are the least likely to attend.
3. **Second-order effects are invisible.** A dining hall closing earlier changes where students study at night, which changes library crowding, which changes how safe commuters feel getting home.
4. **Social contagion is ignored.** Student reaction is not 30,000 independent opinions; it spreads through friend groups, clubs and group chats. A decision that a small, well-connected group finds unfair can become a campus-wide issue in days.
5. **No shared language between staff and students.** Staff talk in budgets and compliance; students talk in lived experience. There is no common artefact both sides can look at.

### 2.4 Problem statement

> NYU decision-makers lack a way to anticipate how campus decisions will affect different groups of students, how those effects will spread socially, and which students will bear the greatest burden, before the decision is made. As a result, avoidable harms to affordability, wellbeing and retention fall disproportionately on the most vulnerable students, and trust between students and the institution erodes.

---

## 3. SDG alignment

### 3.1 Primary: SDG 4, Quality Education

| Target | Text (abridged) | How Simulacra NYU contributes |
|---|---|---|
| **4.3** | Equal access for all to affordable and quality tertiary education | Surfaces affordability shocks (housing, fees, aid rules) before they push students out |
| **4.5** | Eliminate disparities in education and ensure equal access for the vulnerable | Every report breaks impact down by student group, so disparities are visible by default |

### 3.2 Mechanism: SDG 16, Peace, Justice & Strong Institutions

| Target | Text (abridged) | How Simulacra NYU contributes |
|---|---|---|
| **16.7** | Responsive, inclusive, participatory and representative decision-making at all levels | Brings simulated student perspectives into the decision *before* it is final, and gives student government an evidence-based tool |
| **16.6** | Effective, accountable and transparent institutions | Decision briefs document what was considered, which groups were flagged, and what mitigations were chosen |

### 3.3 Supporting SDGs

| SDG | Target | Where it shows up |
|---|---|---|
| **SDG 10**, Reduced Inequalities | 10.2, 10.3 | Equity impact breakdown by income, nationality, first-gen status, disability, commuter status |
| **SDG 3**, Good Health & Well-being | 3.4 (mental health) | Wellbeing index, counselling-capacity and exam-policy scenarios |
| **SDG 11**, Sustainable Cities & Communities | 11.1 (affordable housing) | Housing cost and allocation scenarios in a high-cost city |

### 3.4 One-line pitch

> *A participatory foresight tool that lets NYU decision-makers test campus policies on a simulated, diverse student body, so the effects on equity and access are visible before the decision, not after.*

---

## 4. Goals and non-goals

### 4.1 Goals

- **G1.** Let a staff member describe a campus decision in plain language (or upload the proposal PDF) and get a simulation result in under 10 minutes.
- **G2.** Represent the diversity of the NYU student body with agent personas calibrated to public aggregate data.
- **G3.** Show impact **by student group**, not only on average.
- **G4.** Show how reaction spreads through the student social network over a semester.
- **G5.** Produce a shareable, exportable **decision brief** with equity flags and mitigation ideas.
- **G6.** Allow **side-by-side comparison** of decision variants (e.g. a 6% increase vs. a 3% increase plus an expanded hardship fund).
- **G7.** Be safe to use: no real student records in the MVP, NYU SSO for access, clear uncertainty labelling.

### 4.2 Non-goals

- **Not a predictor.** It does not forecast exact numbers ("312 students will withdraw"). It explores plausible reactions and relative risks.
- **Not a replacement for consultation.** Every brief recommends which real student groups to consult.
- **Not a surveillance tool.** It never models identifiable real students and never ingests individual records.
- **Not a decision-maker.** It does not approve or reject proposals.

---

## 5. Users and stakeholders

### 5.1 Primary users

| Persona | Role | Needs | Typical use |
|---|---|---|---|
| **Policy owner** | Director in Housing, Dining, Registrar, Student Affairs | Fast sanity check, equity flags, evidence for leadership | Runs 2–3 variants of a proposal, exports a brief |
| **Student government representative** | Student Senators Council / school councils | Evidence to argue for affected groups | Re-runs an announced decision, shares the brief at a council meeting |
| **Equity / inclusion officer** | Office of Equity, disability services, OGS | Spot disproportionate burden | Reviews the equity breakdown, adds mitigations |
| **Faculty / instructor** | Policy, economics, public service courses | A teaching tool for interactive policy foresight | Runs scenarios live in class |

### 5.2 Secondary stakeholders

- **Students**, as the people represented and, in later phases, as participants who play agents in multiplayer mode.
- **University leadership**, who receive decision briefs.
- **IT / security**, who approve hosting, SSO and data handling.
- **Institutional Review Board (IRB)**, if the platform is used in research or calibrated with survey data.

---

## 6. Example decision scenarios

These ship as **preset scenarios** so first-time users can see the tool work immediately. Numbers in scenario text are illustrative inputs, not NYU facts.

| # | Proposed decision | Groups the simulation is expected to stress-test | Indicators to watch |
|---|---|---|---|
| 1 | Raise undergraduate housing rates by 6% next year | Low-income, self-funded international, students without NYC family | Financial stress, intent to leave, belonging |
| 2 | Close the main dining hall at 8 pm instead of 10 pm | Athletes, lab students, students with evening classes or jobs | Wellbeing, academic risk, food insecurity signal |
| 3 | Make all large lectures in-person only, no recordings | Commuters, working students, students with disabilities, students who are caregivers | Academic risk, belonging, trust in administration |
| 4 | Cut counselling walk-in hours by a third and move to app-based triage | Students in crisis, students who distrust digital intake, international students | Wellbeing, trust, help-seeking intent |
| 5 | New mandatory attendance policy with grade penalties | Working students, students with chronic illness, student parents | Academic risk, financial stress, fairness perception |
| 6 | Change international student orientation and travel guidance under new federal rules | F-1 / J-1 students, especially those from affected countries | Wellbeing, belonging, intent to leave, trust |
| 7 | Replace a need-based grant with a merit-based scholarship of equal total value | First-gen, low-income students | Financial stress, equity gap, intent to leave |
| 8 | Extend library hours to 24/7 during finals funded by a small student fee | All; commuters benefit unevenly | Academic risk, financial stress, net sentiment |

---

## 7. Product features

### 7.1 MVP (Phase 1)

| Feature | Description |
|---|---|
| **Decision input** | Plain-text description (≥ 40 characters) or uploaded PDF proposal; optional CSV of supporting aggregate data; optional "objective" field (e.g. *"keep housing affordable for Pell students"*) |
| **Campus presets** | Washington Square campus map, NYU-calibrated persona mix, preset scenarios from §6 |
| **Student agents** | 25 agents (configurable 10–50) drawn from NYU personas, with relationships (roommates, classmates, club members, friends) |
| **Semester timeline** | 15 rounds in 3 phases: *Announcement* (weeks 1–2), *Adjustment* (weeks 3–10), *New normal* (weeks 11–15) |
| **Live campus view** | Pixel-art campus; agents move between buildings, chat, protest, form study groups; mood indicators above heads |
| **Agent inspector** | Click any agent to see persona, mood, finances, academic standing, internal thoughts, plan, memory |
| **Chat with an agent** | Ask a simulated student *"why are you upset?"* and get an in-character answer grounded in its memory |
| **Wellbeing dashboard** | Six campus indicators (§11) plotted per round |
| **Equity breakdown** | Each indicator split by student group, with a red flag where a group's change exceeds a threshold relative to the campus average |
| **Social graph** | Force-directed graph of relationships coloured by opinion; shows how reaction clustered and spread |
| **Decision brief** | Generated report: summary, most-affected groups, top objections (quoted from agents), spread analysis, mitigation ideas, groups to consult, uncertainty notes; export to PDF and Markdown |

### 7.2 Version 1 (Phase 2)

| Feature | Description |
|---|---|
| **Variant comparison** | Run up to 3 versions of a decision on the **same seeded population** and compare side by side |
| **Mitigation sandbox** | Add a mitigation (hardship fund, exemption, phased rollout) to a run and re-simulate from the current round |
| **NYU SSO** | Login with NYU credentials; role-based access (viewer, analyst, admin) |
| **Saved workspaces** | Runs, briefs and comments saved per team |
| **Replay** | Every run can be replayed deterministically from its stored event log |
| **Multi-campus presets** | Brooklyn (Tandon) campus map and persona mix |

### 7.3 Version 2 (Phase 3)

| Feature | Description |
|---|---|
| **Multiplayer consultation mode** | Real students take seats as agents (built on the existing multiplayer `/city` mode) in a facilitated session; their actions mix with simulated agents |
| **Survey calibration** | With IRB approval, calibrate persona distributions and reaction priors from aggregated, de-identified NYU survey results |
| **Backtesting library** | Library of past (public) campus decisions with known outcomes, used to measure how often the tool flagged the right groups |
| **Course mode** | Instructor dashboard for running scenarios in class, with student teams proposing and defending variants |

---

## 8. End-to-end user journey

```
 ┌─────────────┐   ┌────────────────┐   ┌───────────────┐   ┌──────────────┐   ┌───────────────┐
 │ 1. Sign in  │──▶│ 2. Describe the│──▶│ 3. Configure  │──▶│ 4. Watch the │──▶│ 5. Read the   │
 │  (NYU SSO)  │   │    decision    │   │   population  │   │   semester   │   │  equity brief │
 └─────────────┘   └────────────────┘   └───────────────┘   └──────────────┘   └───────┬───────┘
                                                                                        │
       ┌────────────────────────────────────────────────────────────────────────────────┘
       ▼
 ┌──────────────┐   ┌────────────────┐   ┌─────────────────┐
 │ 6. Try a     │──▶│ 7. Compare     │──▶│ 8. Export brief │
 │  mitigation  │   │   variants     │   │  and consult    │
 └──────────────┘   └────────────────┘   └─────────────────┘
```

**Step-by-step (Scenario 1, housing increase):**

1. **Sign in.** A Housing analyst signs in with NYU SSO and lands on the workspace.
2. **Describe the decision.** They upload the draft rate proposal PDF and add the objective *"minimise harm to students on full need-based aid."*
3. **Configure the population.** They keep the default NYU undergraduate mix, set 30 agents, and tick "oversample international and Pell-eligible students" so small groups are visible.
4. **Watch the semester.** Over ~5 minutes the campus fills. In *Announcement*, low-income agents become anxious; an international student agent tells their roommate they may move to an off-campus sublet in another borough. In *Adjustment*, a cluster of first-gen agents in the same residence hall organises a petition; commuter agents are largely unaffected. In *New normal*, some agents take extra work shifts and their academic-risk scores rise.
5. **Read the brief.** The equity breakdown flags *low-income* and *self-funded international* students: financial stress up sharply versus the campus average, intent-to-leave up. The top quoted objection is that the increase arrives after aid packages are already set.
6. **Try a mitigation.** They add *"increase housing grants for students with full need by the same amount."* The simulation re-runs from the announcement round on the same seed.
7. **Compare variants.** Side-by-side: the mitigated variant removes most of the low-income flag; the international flag remains because those students are not aid-eligible.
8. **Export and consult.** The brief recommends consulting the Office of Global Services and international student groups specifically. The analyst exports the PDF and attaches it to the proposal.

---

## 9. System architecture

### 9.1 High-level

```
                    ┌──────────────────────────────────────────────┐
                    │                  Browser                     │
                    │  Next.js 16 · React · Phaser 3 · Tailwind 4  │
                    │  Campus view · Dashboard · Equity · Brief     │
                    └───────────────┬──────────────────────────────┘
                     HTTPS (REST)   │   WSS (Socket.IO / WebSocket)
                    ┌───────────────▼──────────────────────────────┐
                    │        API gateway / reverse proxy           │
                    │      TLS · NYU SSO (SAML/OIDC) · rate limit   │
                    └───────────────┬──────────────────────────────┘
                                    │
      ┌─────────────────────────────▼─────────────────────────────────────┐
      │                       FastAPI backend (Python 3.12)               │
      │                                                                   │
      │  routers/                                                         │
      │   ├─ simulate.py   POST /simulate · Socket.IO start_sim, chat     │
      │   ├─ extract.py    POST /context/sources · POST /extract          │
      │   ├─ city.py       multiplayer campus (WS /city/ws)               │
      │   ├─ scenarios.py  (new) presets, variants, comparisons           │
      │   └─ briefs.py     (new) decision brief generate / export         │
      │                                                                   │
      │  graph/ (LangGraph)                                               │
      │   build_context → parse_decision → generate_students → run_round⟲ │
      │   memory.py (Park et al.) · run_round.py (opinion dynamics)       │
      │                                                                   │
      │  services/                                                        │
      │   context_store · mongo_store · campus_report (new) · equity (new)│
      └───────┬──────────────────────────┬──────────────────────┬─────────┘
              │                          │                      │
     ┌────────▼────────┐       ┌─────────▼─────────┐   ┌────────▼────────┐
     │   MongoDB       │       │  LLM endpoint     │   │  Object storage │
     │ runs, events,   │       │ OpenAI-compatible │   │ uploaded PDFs,  │
     │ agents, briefs, │       │ (local MLX / vLLM │   │ exported briefs │
     │ users, audit    │       │  / hosted API)    │   │                 │
     └─────────────────┘       └───────────────────┘   └─────────────────┘
              ▲
     ┌────────┴────────┐
     │  sim_worker.py  │  headless worker for multiplayer consultation sessions
     └─────────────────┘
```

### 9.2 What is reused vs. new

| Layer | Reused from Simulacra | New for NYU |
|---|---|---|
| Frontend shell | Next.js app, Phaser `WorldScene`, `EventBridge`, `NPCManager`, `Pathfinder`, `OccupancyGrid`, dashboard, social graph, NPC modals | Campus map generator, campus building registry, equity panel, variant comparison view, brief viewer, SSO login |
| Backend API | FastAPI app, Socket.IO streaming, PDF/CSV extraction, context store | Scenario presets, variant runs, brief export, auth middleware, audit logging |
| Simulation graph | LangGraph pipeline, memory stream, reflection, planning, Deffuant/Baumann dynamics, swarm mode | NYU persona generator, campus-specific actions, semester phases, campus indicators, equity aggregation |
| Persistence | `MongoCityStore` for multiplayer | Collections for runs, variants, briefs, users, audit log |
| LLM layer | `invoke_llm_structured` / `invoke_llm_json` with JSON repair and think-tag stripping | Prompt pack rewritten for campus context; model routing (small model for agent turns, larger for briefs) |

### 9.3 Request flow for a single run

1. Browser uploads the proposal → `POST /context/sources` → text extracted, summarised, stored; returns `source_id`.
2. Browser calls `POST /simulate` with `PolicyInput` (source ids, notes, objective, population config) → returns `simulation_id`.
3. Browser opens Socket.IO and emits `start_sim { simulation_id }`.
4. Backend runs the LangGraph pipeline; after each node it streams setup progress, then per-round events (`chat`, `move`, `protest`, `mood_shift`, plus new campus events) and indicator updates.
5. Frontend `useSimulation` hook routes events through `adapter.ts` → `EventBridge` → Phaser and React panels.
6. At the end, backend computes the equity breakdown and generates the decision brief; `GET /simulations/{id}/brief` returns it; `POST /simulations/{id}/brief/export` renders PDF.
7. Every event is persisted so the run can be replayed (`replayStore`).

---

## 10. Simulation engine

### 10.1 Pipeline

The existing LangGraph pipeline is kept; node responsibilities change:

```
START
  │
  ▼
build_context      Merge decision text, uploaded PDFs, CSV aggregates, objective
  │
  ▼
parse_decision     LLM → DecisionAnalysis: affected offices, affected student groups,
  │                cost/benefit channels, controversy level, likely objections
  ▼
generate_students  Sample personas from the NYU population model (§10.2),
  │                LLM writes bios, builds relationship graph (§10.3)
  ▼
run_round ⟲        For each agent: perceive → retrieve → reflect → plan → act
  │                Then: opinion dynamics, indicator update, equity snapshot
  ▼ (after round 15)
build_brief        Equity aggregation + LLM-written decision brief
  │
END
```

Swarm mode (`SWARM=true`) keeps its two-step round: an orchestrator picks which agents *initiate* interactions this round (e.g. the RA, the club president, the student journalist), then all agents react. This scales better and produces more realistic "who starts the conversation" dynamics.

### 10.2 Student and staff personas

**Role taxonomy** (replaces `worker`, `business_owner`, `farmer`, …):

| Role id | Description | Key attributes that drive reactions |
|---|---|---|
| `undergrad_domestic` | Domestic undergraduate, residential | Aid level, year, school, housing |
| `undergrad_international` | International undergraduate (F-1) | Visa constraints, home country, self-funded vs. scholarship, time zone family ties |
| `first_gen` | First-generation college student | Aid level, work hours, familiarity with university systems |
| `commuter` | Lives off-campus, often outer boroughs or NJ | Commute time, transit dependence, evening safety |
| `working_student` | Works ≥ 15 hrs/week | Schedule rigidity, income dependence |
| `student_parent_caregiver` | Has caregiving duties | Schedule rigidity, childcare |
| `disability_registered` | Registered with disability services | Accommodation dependence |
| `student_athlete` | Varsity athlete | Training schedule, dining timing |
| `grad_masters` | Master's student, often self-funded | Loan burden, short programme length |
| `grad_phd_ta` | PhD student / teaching assistant | Stipend, teaching load, union membership |
| `transfer` | Transfer student | Weaker social ties, credit transfer issues |
| `resident_assistant` | RA, staff-student hybrid | Information broker, high reputation |
| `student_leader` | Student government / club president | High reputation, initiator in swarm mode |
| `student_journalist` | Writes for the student newspaper | Amplifies events campus-wide |
| `faculty` | Instructor | Implements academic policies |
| `admin_staff` | Office staff who own the decision | Defends rationale, can propose mitigations |

**Persona schema** (extends the existing `NPC` model):

```python
class StudentAgent(BaseModel):
    id: str
    name: str
    role: StudentRole                      # taxonomy above
    school: Literal["CAS", "Stern", "Tandon", "Tisch", "Steinhardt",
                    "Gallatin", "SPS", "Silver", "Wagner", "Other"]
    year: Literal["first_year", "sophomore", "junior", "senior",
                  "masters", "phd", "staff"]
    pronouns: str
    bio: str
    persona: str
    home_region: str                       # e.g. "Queens, NY", "Mumbai, India"
    # Equity dimensions (used for breakdowns; synthetic only)
    income_band: Literal["low", "middle", "high"]
    aid_status: Literal["full_need", "partial_aid", "merit_only", "none", "stipend"]
    first_gen: bool
    international: bool
    commuter: bool
    disability_registered: bool
    works_hours_per_week: int = Field(ge=0, le=40)
    housing: Literal["nyu_residence", "off_campus_shared", "family_home", "other"]
    # Dynamic state (updated each round, all in [0, 1])
    financial_stress: float
    academic_risk: float
    wellbeing: float
    belonging: float
    trust_in_admin: float
    intent_to_leave: float
    mood: MoodLiteral                      # existing 6-step ladder
    stance: float = Field(ge=-1, le=1)     # opposition (-1) ↔ support (+1); replaces political_leaning
    reputation: float = Field(ge=0, le=1)
    beliefs: list[str]
    x: int
    y: int
```

**Sampling.** A `PopulationModel` holds the share of each role and the joint distribution of equity dimensions for a chosen campus preset. Users can **oversample** small groups so they appear in a 25-agent run; reports always re-weight back to the real campus mix when showing campus-wide averages.

### 10.3 Relationship graph

Relationships are typed so influence is realistic:

| Type | How formed | Default trust / affinity |
|---|---|---|
| `roommate` | Same residence and year | High / high |
| `classmate` | Same school and year | Medium / medium |
| `club` | Shared interest tags | Medium / high |
| `team` | Both student athletes | High / high |
| `lab_or_cohort` | Same PhD programme | High / medium |
| `ra_resident` | RA ↔ residents of the hall | Medium / medium |
| `online_follower` | Followers of student journalist or leaders | Low / variable |
| `staff_contact` | Student ↔ admin/faculty | Variable / low |

The Keep / Compromise / Adopt rule from the base project is kept: weak ties keep their own view, moderate ties compromise, very strong ties (roommates, teammates) can adopt.

### 10.4 Cognitive loop (Park et al., 2023)

Kept from `graph/memory.py`, retuned for campus life:

- **Memory stream.** Observations (*"Housing email said rates go up 6% in August"*), conversations, reflections and plans, each with an importance score.
- **Retrieval.** Top-K (`MEMORY_TOP_K = 8`) by recency × importance × relevance.
- **Reflection.** When recent importance passes `REFLECTION_THRESHOLD = 25`, the agent writes a higher-level insight (*"NYU keeps adding costs after my aid is fixed; I need a plan B"*).
- **Planning.** One-sentence plan revised each round.
- **Action.** Chosen from a campus action set (§10.6).

### 10.5 Opinion dynamics (Peralta et al., 2022)

Kept from `graph/nodes/run_round.py` with the variable renamed from political leaning to **stance on the decision**:

- **Deffuant bounded confidence.** Two agents only move toward each other if `|stance_i − stance_j| < ε` (currently `ε = 0.7`). This produces echo chambers inside residence halls or clubs.
- **Baumann controversy amplification.** For high-controversy decisions, stance drifts toward the extremes: `drift = 0.02 · tanh(α · x)`.
- **Mood contagion.** Mood spreads with effectively no confidence bound (`ε_mood = 1.1`).
- **Influence factor `I_ij`.** Driven by trust, affinity and the speaker's reputation; RAs, student leaders and the student journalist have high reputation and act as amplifiers.

### 10.6 Campus action set

| Event type | Meaning | Visual |
|---|---|---|
| `chat` | Conversation with another agent | Speech bubble |
| `move` | Go to a campus location | Walk animation |
| `protest` | Join or organise a petition, sit-in or rally | Protest effect at location |
| `mood_shift` | Mood changes | Emoji above head |
| `seek_help` *(new)* | Visit wellness, advising, financial aid, OGS | Agent walks to the office |
| `adjust_finances` *(new)* | Take extra shifts, cancel meal plan, move off-campus | Money effect |
| `academic_change` *(new)* | Drop a class, reduce credits, take leave | Book/warning icon |
| `organise` *(new)* | Start a group chat, study group, mutual-aid fund | Group ring around agents |
| `publish` *(new)* | Student journalist publishes a story | Campus-wide flash, raises salience |
| `admin_response` *(new)* | Admin agent clarifies, offers mitigation | Notice-board effect |

### 10.7 Semester timeline

| Phase | Rounds | Campus time | What typically happens |
|---|---|---|---|
| **1. Announcement** | 1–5 | Weeks 1–2 after the decision is announced | Information spreads unevenly; first emotional reactions; the student paper picks it up |
| **2. Adjustment** | 6–10 | Weeks 3–10 | Students change behaviour (jobs, housing, classes); organising peaks; admin responds |
| **3. New normal** | 11–15 | Weeks 11–15 | Effects settle; lasting changes in belonging, academic risk and intent to leave |

### 10.8 Determinism and fallbacks

- Every run stores a **seed** for persona sampling, relationship generation and the order of agent turns so variants can share the same population.
- LLM calls have a timeout (`LLM_TIMEOUT`); on failure the agent falls back to a rule-based reaction derived from its attributes (the pattern already used by `ScriptedEngine` in `sim_worker.py`), and the event is marked `fallback: true` in the log and in the brief's uncertainty section.

---

## 11. Campus wellbeing metrics

These replace the base project's *price index, unemployment and social unrest*. All are in `[0, 1]` per agent; campus values are population-weighted means.

| Indicator | Meaning | Main drivers |
|---|---|---|
| **Financial stress** | How hard it is to cover tuition, housing, food, transit | Decision cost channel × (1 − aid coverage) × income band |
| **Academic risk** | Likelihood of falling behind (failing, dropping courses) | Work hours, schedule conflicts, wellbeing, accommodation loss |
| **Wellbeing** | Mental and physical health proxy | Mood, stress, sleep/food disruption, help access |
| **Belonging** | Feeling of being part of NYU | Social ties, perceived fairness, being heard |
| **Trust in administration** | Belief that the institution acts in good faith | Perceived fairness, transparency, admin responses |
| **Intent to leave** | Considering transfer, leave of absence or withdrawal | Financial stress, belonging, academic risk |

**Composite campus wellbeing index (CWI):**

```
CWI = 0.20·(1 − financial_stress) + 0.20·(1 − academic_risk) + 0.20·wellbeing
    + 0.15·belonging + 0.10·trust_in_admin + 0.15·(1 − intent_to_leave)
```

Weights are configurable per workspace and are always shown on the dashboard.

**Equity gap.** For each indicator and each group *g*:

```
gap_g = (Δ indicator for group g) − (Δ indicator for campus)
```

A group is **flagged** when `|gap_g| ≥ 0.10` in the harmful direction **and** the group has at least 3 agents in the run (otherwise the brief says the sample is too small and suggests oversampling).

---

## 12. Data model

### 12.1 MongoDB collections

| Collection | Key fields | Notes |
|---|---|---|
| `users` | `_id`, `netid_hash`, `role`, `workspace_ids`, `created_at` | NetID stored hashed; role ∈ viewer / analyst / admin |
| `workspaces` | `_id`, `name`, `members`, `settings` (CWI weights, campus preset) | One per team/office |
| `sources` | `_id`, `kind`, `filename`, `summary`, `preview_text`, `storage_key`, `workspace_id` | Uploaded PDFs/CSVs (aggregate data only) |
| `scenarios` | `_id`, `title`, `decision_text`, `objective`, `source_ids`, `population_config`, `seed` | A decision and its settings |
| `runs` | `_id`, `scenario_id`, `variant_label`, `status`, `model`, `started_at`, `finished_at`, `fallback_count` | One simulation execution |
| `agents` | `_id`, `run_id`, persona fields, `final_state` | Synthetic only |
| `relationships` | `run_id`, `source_id`, `target_id`, `type`, `trust`, `affinity` | |
| `events` | `run_id`, `round`, `agent_id`, `event_type`, `message`, `data`, `fallback` | Append-only, used for replay |
| `indicators` | `run_id`, `round`, `campus`, `by_group` | Per-round snapshot |
| `briefs` | `_id`, `run_id`, `sections`, `flags`, `export_keys`, `created_by` | Generated decision brief |
| `audit_log` | `actor`, `action`, `target`, `timestamp`, `ip_hash` | Who ran/exported what |
| *(existing multiplayer)* `world`, `config`, `players`, `pending_actions`, `chat_messages`, `crises`, `deals`, `counters` | | Used by consultation mode |

### 12.2 Indexes

- `events`: `{ run_id: 1, round: 1 }`
- `indicators`: `{ run_id: 1, round: 1 }` unique
- `runs`: `{ scenario_id: 1, created_at: -1 }`
- `audit_log`: `{ timestamp: -1 }`, TTL per retention policy

### 12.3 Retention

- Uploaded sources and runs: kept 1 academic year by default, configurable per workspace.
- Audit log: kept per NYU IT policy.
- Users can delete their own runs and sources at any time.

---

## 13. API specification

### 13.1 Existing endpoints (kept)

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/context/sources` | Upload a PDF/CSV/text source; returns `ContextSourceResponse` |
| `POST` | `/extract` | Extract text from a file |
| `POST` | `/simulate` | Create a simulation from `PolicyInput`; returns `simulation_id` |
| `GET` | `/simulations/{id}/report` | Existing economic report (to be replaced by brief) |
| `GET` | `/city/health` | Multiplayer health |
| `POST` | `/city/restart` | Restart multiplayer world |
| `WS` | `/city/ws` | Multiplayer state stream |
| Socket.IO | `start_sim` | Start a run and stream events |
| Socket.IO | `chat_with_npc` | Chat with an agent |

### 13.2 New endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/auth/login` · `/auth/callback` · `/auth/logout` | NYU SSO |
| `GET` | `/me` | Current user and workspaces |
| `GET` | `/presets/campuses` | Campus presets (map id, population model) |
| `GET` | `/presets/scenarios` | Preset decision scenarios |
| `POST` | `/scenarios` | Create a scenario |
| `POST` | `/scenarios/{id}/variants` | Create a variant on the same seed |
| `POST` | `/runs/{id}/mitigations` | Add a mitigation and re-run from a given round |
| `GET` | `/runs/{id}` | Run status and metadata |
| `GET` | `/runs/{id}/events?from_round=` | Event log for replay |
| `GET` | `/runs/{id}/indicators` | Per-round campus and group indicators |
| `GET` | `/runs/{id}/equity` | Equity gaps and flags |
| `GET` | `/compare?run_ids=a,b,c` | Side-by-side comparison |
| `GET` | `/runs/{id}/brief` | Decision brief JSON |
| `POST` | `/runs/{id}/brief/export` | Render brief to PDF / Markdown |
| `DELETE` | `/runs/{id}` · `/sources/{id}` | User-initiated deletion |

### 13.3 Example: create and run a scenario

```http
POST /simulate
Content-Type: application/json

{
  "primary_policy_source_id": "src_8f2c",
  "notes_text": "Undergraduate housing rates increase 6% from fall. No change to aid formula.",
  "objective": "Minimise harm to students on full need-based aid",
  "num_rounds": 15,
  "num_npcs": 30,
  "map_id": "nyu_wsq",
  "population": { "preset": "nyu_undergrad", "oversample": ["international", "low_income"] },
  "seed": 42
}
```

```json
{ "simulation_id": "sim_01J...", "status": "created" }
```

### 13.4 Example: equity response

```json
{
  "run_id": "sim_01J...",
  "campus_delta": { "financial_stress": 0.08, "intent_to_leave": 0.03, "cwi": -0.04 },
  "groups": [
    { "group": "low_income", "n": 7, "delta": { "financial_stress": 0.24 }, "gap": 0.16, "flag": true },
    { "group": "international", "n": 6, "delta": { "financial_stress": 0.21 }, "gap": 0.13, "flag": true },
    { "group": "commuter", "n": 5, "delta": { "financial_stress": 0.01 }, "gap": -0.07, "flag": false }
  ],
  "notes": ["2 agent turns used rule-based fallback"]
}
```

---

## 14. Frontend

### 14.1 Pages

| Route | Purpose |
|---|---|
| `/` | Landing page, sign in, preset scenarios |
| `/simulate` | Decision input → live campus run (existing page, re-skinned) |
| `/runs/[id]` | Results: dashboard, equity, social graph, brief |
| `/compare` | Side-by-side variants |
| `/city` | Multiplayer consultation session (existing) |
| `/workspace` | Saved scenarios, runs and briefs |

### 14.2 Components

| Component | Change |
|---|---|
| `PolicyInput.tsx` | Rename to *Decision input*; add objective, campus preset, population/oversampling controls, preset scenarios |
| `GameCanvas.tsx` / `WorldScene.ts` | Load campus map instead of city |
| `map/CityGenerator.ts`, `CitypackRegistry.ts` | New `CampusGenerator.ts` and `CampusBuildingRegistry.ts` with residence halls, library, dining, classrooms, student centre, wellness centre, offices, subway entrance |
| `NPC.ts`, `NPCCharacterRegistry.ts` | Sprites per role; badge for RA, student leader, journalist |
| `effects/` | Add `SeekHelpEffect`, `OrganiseEffect`, `PublishEffect`; reuse `ProtestEffect`, money effects |
| `Dashboard.tsx`, `lib/metricsEngine.ts` | Replace price/unemployment/unrest with the six campus indicators and CWI |
| *new* `EquityPanel.tsx` | Group × indicator heatmap with flags and sample sizes |
| `SocialGraph.tsx` | Colour nodes by stance, edge style by relationship type |
| `NPCProfileModal.tsx` | Show persona, equity attributes, six indicators, memory, plan |
| `EconomicReportModal.tsx` | Replace with `DecisionBrief.tsx` + export |
| *new* `CompareView.tsx` | Variant comparison charts |

### 14.3 Accessibility

- WCAG 2.1 AA: keyboard navigation for every panel, focus states, colour-blind-safe palettes for stance and flags, text equivalents for everything shown only on the canvas (a live event list mirrors the campus view).
- A "reduced motion" setting disables flashes and floating effects.

---

## 15. Data sources and calibration

### 15.1 MVP: public aggregate data only

| Source | Used for |
|---|---|
| NYU Common Data Set (public) | Enrolment mix, aid share, residency |
| IPEDS (U.S. Department of Education) | Cross-check of enrolment and aid aggregates |
| Open Doors (IIE) | International student context |
| NYU public announcements and policy pages | Preset scenario text |
| NYC open data (transit, rent) | Commuter and off-campus cost context |

Persona proportions are derived from these aggregates and stored in versioned `population_models/*.json` files with a citation per number.

### 15.2 Later: institutional data (requires approval)

- Aggregated, de-identified survey results (e.g. student experience surveys) to calibrate how strongly groups react to cost, schedule and access changes.
- Only aggregates with minimum cell sizes; **never** individual records.
- Requires sign-off from the data owner, NYU IT security and, where it counts as research, the IRB.

---

## 16. Privacy, ethics and compliance

### 16.1 Principles

1. **Synthetic people only.** Agents are generated; none correspond to a real student. Names are drawn from a generic name list and are never real NetIDs.
2. **No individual student data.** The MVP accepts only public or aggregate data. Upload validation rejects files that look like rosters (columns such as NetID, N-number, email, DOB).
3. **FERPA by design.** Because no education records are ingested, FERPA-protected data is out of scope. Any future integration must go through NYU's FERPA review.
4. **Honest uncertainty.** Every chart and brief carries a banner: *"Simulated reactions from AI agents. Use to explore and to decide whom to consult, not as a forecast."*
5. **Consult, don't replace.** Every brief ends with "Groups to consult" and suggested questions for them.
6. **Bias awareness.** LLMs can stereotype. Mitigations are listed in §16.2.
7. **No targeting.** The tool must not be used to identify or act against student organisers. Workspaces cannot export per-agent "organiser" lists; terms of use prohibit this.

### 16.2 Bias mitigation

- Persona prompts describe circumstances (aid, schedule, visa), not stereotypes tied to nationality, race or religion.
- A **stereotype check** prompt reviews generated bios and flags caricatured content before the run starts.
- **Counterfactual test** in CI: swap a single attribute (e.g. home country) holding everything else fixed and check that reactions change only through the circumstance-linked channels.
- Equity results with fewer than 3 agents in a group are marked "insufficient sample."

### 16.3 LLM data handling

- Default deployment uses a **self-hosted** OpenAI-compatible model (the base project already supports `mlx_lm.server`; production would use vLLM on NYU-managed GPUs) so decision documents never leave NYU infrastructure.
- If a hosted API is used, only after an NYU vendor/data review, with zero-retention terms, and only for non-confidential scenarios.

### 16.4 Governance

- A small **advisory group** (student government, an equity officer, a faculty member in policy or data science) reviews preset scenarios, metric weights and the brief template each semester.
- Change log of model, prompt and population-model versions; each run records the versions it used.

---

## 17. Validation and evaluation

Because outputs are qualitative and stochastic, validation has several layers:

| Layer | Method | Pass criterion |
|---|---|---|
| **Face validity** | Students from each persona group review agent transcripts and rate realism (1–5) | Mean ≥ 3.5 per group |
| **Expert review** | Staff from Housing, OGS, wellness and advising review briefs for 5 presets | ≥ 80% of flagged groups judged plausible; no harmful omissions |
| **Backtesting** | Simulate 5–10 past, publicly documented campus decisions (at NYU or peer universities) and compare flagged groups with documented reactions | Documented most-affected group appears in the flags in ≥ 70% of cases |
| **Stability** | Run each preset with 10 seeds | Same top-2 flagged groups in ≥ 8/10 runs |
| **Sensitivity** | Vary ε, reflection threshold and CWI weights ±20% | Direction of campus Δ unchanged |
| **Counterfactual fairness** | See §16.2 | No change in reaction from protected attributes alone |
| **Fallback rate** | Share of agent turns using rule-based fallback | < 5% per run in production |

Results are published in `docs/validation/` each release.

---

## 18. Security

| Area | Control |
|---|---|
| Authentication | NYU SSO (SAML or OIDC via the university identity provider); no local passwords |
| Authorisation | Role-based (viewer / analyst / admin), enforced per workspace on every endpoint and socket event |
| Transport | TLS everywhere; WSS for sockets |
| CORS | Replace the current `cors_allowed_origins="*"` on the Socket.IO server with the explicit `ALLOWED_ORIGINS` list |
| Secrets | Environment variables from a secrets manager; nothing in the repo; `.env*` stays git-ignored |
| Uploads | Size limit (e.g. 20 MB), MIME sniffing, PDF parsing in a sandboxed worker, roster detection (§16.1) |
| Prompt injection | Uploaded documents are wrapped as data in prompts; agents cannot call tools; outputs are validated against Pydantic schemas |
| Rate limiting | Per-user limits on runs and chat messages |
| Audit | All runs, exports and deletions written to `audit_log` |
| Dependencies | Dependabot / Renovate, `uv lock` and `bun.lock` committed, weekly vulnerability scan |
| Pen test | Before pilot launch, via NYU IT security |

---

## 19. Infrastructure and deployment

### 19.1 Environments

| Env | Purpose | Data |
|---|---|---|
| `local` | Developer laptop (`run.sh`, local MongoDB, local MLX model) | Synthetic |
| `staging` | Integration testing, demo to stakeholders | Synthetic |
| `pilot` | Limited users from 2–3 offices + student government | Public/aggregate |
| `production` | Campus-wide | Public/aggregate (+ approved aggregates later) |

### 19.2 Topology (production)

- **Frontend:** Next.js container (`frontend/Dockerfile`, `prod` target) behind the reverse proxy, or a static/edge host if NYU policy allows.
- **Backend:** FastAPI + Socket.IO container (`backend/Dockerfile`, `prod` target), 2+ replicas with sticky sessions for sockets.
- **Worker:** `sim_worker.py` container for consultation sessions; job queue (e.g. Redis + RQ/Arq) for long runs so API replicas stay responsive.
- **Database:** MongoDB (NYU-managed or Atlas in an approved region) with daily backups and point-in-time restore.
- **LLM serving:** vLLM serving an open-weight instruction model on NYU GPU resources; a smaller model for agent turns and a larger one for briefs.
- **Object storage:** S3-compatible bucket for uploads and exported briefs, server-side encryption.

### 19.3 CI/CD

```
push / PR ─▶ lint (ruff, biome) ─▶ type check (mypy/pyright, tsc)
          ─▶ unit tests (pytest, vitest) ─▶ build images
          ─▶ integration tests (docker-compose, mock LLM)
          ─▶ deploy to staging (main branch)
          ─▶ manual approval ─▶ deploy to pilot / production (tags)
```

### 19.4 Cost drivers

The main variable cost is LLM tokens: roughly *agents × rounds × (1 perceive/plan/act call + occasional reflection)*. A 30-agent, 15-round run is on the order of 500–700 LLM calls. Controls: swarm mode (fewer full calls per round), caching of persona generation per seed, a small model for routine turns, and per-workspace run quotas.

---

## 20. Observability

| Signal | Tooling | Examples |
|---|---|---|
| Logs | Structured JSON logs (existing `logging` setup) shipped to the central log store | Run id, round, agent id, latency, fallback |
| Metrics | Prometheus / OpenTelemetry | Run duration, LLM latency p50/p95, fallback rate, socket connections, error rate |
| Traces | OpenTelemetry spans per LangGraph node and LLM call | Slow-node diagnosis |
| LLM quality | Sample 1% of agent turns for schema-failure rate and stereotype flags | Alert if schema failures > 2% |
| Alerts | On-call channel | API 5xx > 1%, run failure > 5%, LLM endpoint down |

---

## 21. Testing strategy

| Level | Tooling | What is covered |
|---|---|---|
| Unit (backend) | `pytest` (existing `backend/tests/`) | Memory retrieval, reflection trigger, Deffuant/Baumann updates, indicator math, equity gap and flagging, persona sampling, roster detection |
| Unit (frontend) | `vitest` (existing `Pathfinder.test.ts`, `OccupancyGrid.test.ts`) | Campus generator, metrics engine, adapter mapping of new event types |
| Contract | Pydantic schemas ↔ TypeScript types | Generated TS types from OpenAPI; CI fails on drift |
| Integration | `docker-compose.dev.yml` + mock LLM returning fixtures | Full run end-to-end, replay equality, brief generation |
| E2E | Playwright (existing `scripts/record-demo.js` uses a browser driver) | Sign in → run preset → open equity → export brief |
| Regression | Existing `test_bug_regressions.py` pattern | Each fixed bug gets a test |
| Evaluation | §17 harness, run nightly on staging | Stability, counterfactual, fallback rate |
| Load | Locust / k6 | 50 concurrent runs, 500 socket clients |

---

## 22. Repository change map

| Path | Change |
|---|---|
| `backend/config.py` | Add `CAMPUS_PRESET`, CWI weights, equity flag threshold, min group size |
| `backend/models/schemas.py` | `StudentAgent`, `StudentRole`, typed `Relationship`, new event types, `DecisionAnalysis`, `EquityReport`, `DecisionBrief`; `PolicyInput` gains `population` and `seed` |
| `backend/models/state.py` | Replace `economic_indicators` with `campus_indicators` and `group_indicators` |
| `backend/graph/prompts.py` | Rewrite all prompts for campus context; add stereotype-check prompt |
| `backend/graph/names.py` | Keep generic name list |
| `backend/graph/nodes/parse_policy.py` | Becomes `parse_decision.py` |
| `backend/graph/nodes/npc_orchestrator.py` | Persona sampling from `PopulationModel`, typed relationships |
| `backend/graph/nodes/run_round.py`, `run_round_swarm.py` | Stance instead of political leaning; campus actions; indicator updates; equity snapshot each round |
| `backend/graph/builder.py`, `builder_swarm.py` | Add `build_brief` node |
| `backend/services/economic_report.py` | Replaced by `campus_report.py` (brief) and `equity.py` |
| `backend/services/population.py` *(new)* | Load and sample `population_models/*.json` |
| `backend/population_models/nyu_undergrad.json` *(new)* | Cited aggregate proportions |
| `backend/routers/scenarios.py`, `briefs.py`, `auth.py` *(new)* | Endpoints in §13.2 |
| `backend/routers/simulate.py` | Auth on socket events, explicit CORS origins |
| `backend/sim_worker.py` | Campus seats for consultation mode |
| `frontend/src/game/map/CampusGenerator.ts` *(new)* | Campus layout |
| `frontend/src/game/map/CampusBuildingRegistry.ts` *(new)* | Building types and locations |
| `frontend/src/lib/metricsEngine.ts` | Six indicators + CWI |
| `frontend/src/lib/adapter.ts`, `types/` | New event types and fields |
| `frontend/src/components/*` | See §14.2 |
| `docs/validation/` *(new)* | Evaluation results |
| `NYU_PROJECT.md` | This document |

---

## 23. Roadmap

Timeline assumes a team of 4–5 working part-time across one semester plus a pilot.

### Phase 0: Foundation (weeks 1–2)

- Fork, local setup, read through the engine; confirm licence with the original authors (see §29).
- Write `population_models/nyu_undergrad.json` from public data with citations.
- Define the agent schema, campus indicators and equity rules (this document).
- **Exit:** Schema PR merged; three preset scenarios written.

### Phase 1: MVP (weeks 3–8)

| Week | Deliverable |
|---|---|
| 3 | New schemas, persona sampler, typed relationships; unit tests |
| 4 | Campus prompts, `parse_decision`, campus actions; fallback rules |
| 5 | Indicator updates, equity aggregation, per-round snapshots |
| 6 | Campus map, building registry, sprites, new effects |
| 7 | Dashboard, equity panel, social graph colouring, agent inspector |
| 8 | Decision brief generation and PDF export; preset scenarios end-to-end |

- **Exit:** All 8 presets run end-to-end in < 10 minutes with fallback rate < 10%; demo to student government.

### Phase 2: Pilot-ready V1 (weeks 9–14)

| Week | Deliverable |
|---|---|
| 9 | NYU SSO, roles, workspaces, audit log |
| 10 | Seeded variants, mitigation re-runs, compare view |
| 11 | Security hardening (CORS, upload checks, rate limits), observability |
| 12 | Validation harness (§17); first face-validity and expert-review round |
| 13 | Staging deployment, load test, accessibility audit |
| 14 | Fixes from review; pilot onboarding guide |

- **Exit:** Expert review pass criteria met; security review signed off.

### Phase 3: Pilot (weeks 15–22)

- 2–3 offices (e.g. Housing, Student Affairs) plus student government use it on real upcoming decisions.
- Bi-weekly feedback sessions; measure the success metrics in §26.
- **Exit:** Go / no-go for campus-wide launch.

### Phase 4: Scale and V2 (after pilot)

- Multiplayer consultation sessions with real students.
- Brooklyn (Tandon) campus preset; graduate population model.
- Survey calibration (with approvals); backtesting library; course mode.

---

## 24. Team and roles

| Role | Responsibilities |
|---|---|
| **Product lead** | Scope, stakeholder relationships with NYU offices and student government, roadmap |
| **Simulation / ML engineer** | LangGraph pipeline, prompts, persona sampling, opinion dynamics, evaluation harness |
| **Backend engineer** | FastAPI, MongoDB, auth, job queue, APIs, security |
| **Frontend / game engineer** | Next.js, Phaser campus, dashboards, equity and compare views, accessibility |
| **Research & equity advisor** | Population model sources, metric definitions, bias review, IRB liaison |
| **Advisors** | Faculty in public policy / data science; student government representative; equity officer |

---

## 25. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Users treat outputs as predictions | High | High | Uncertainty banners, "groups to consult" section, training for pilot users, no point forecasts |
| LLM stereotypes groups | Medium | High | Circumstance-based personas, stereotype check, counterfactual tests, advisory review |
| Low trust from students ("AI decides for us") | Medium | High | Student government as co-owner, open methodology, consultation mode, publish validation results |
| Misuse to anticipate and suppress organising | Low | High | Terms of use, no organiser export, audit log, advisory oversight |
| Data governance blocks institutional data | Medium | Medium | MVP built entirely on public aggregates; institutional data is optional |
| LLM cost or latency too high | Medium | Medium | Swarm mode, small model for turns, quotas, self-hosted serving |
| Hallucinated policy facts in briefs | Medium | Medium | Briefs cite only the uploaded sources and simulation events; facts outside them are labelled as assumptions |
| Licence ambiguity of the base project | Medium | Medium | Confirm licence with original authors before any production use (§29) |
| Small team, part-time | High | Medium | Strict MVP scope; presets before custom features |

---

## 26. Success metrics

### 26.1 Product metrics (pilot)

| Metric | Target |
|---|---|
| Decisions run through the tool before finalisation | ≥ 5 in the pilot |
| Briefs attached to a real proposal or council discussion | ≥ 3 |
| Pilot users rating the brief "useful" or "very useful" | ≥ 70% |
| Decisions where the tool led to a new consultation or mitigation | ≥ 2 |
| Median time from input to brief | ≤ 10 minutes |

### 26.2 Quality metrics

See §17: face validity ≥ 3.5/5, backtesting hit rate ≥ 70%, stability ≥ 8/10, fallback < 5%.

### 26.3 Impact metrics (SDG-linked, longer term)

| SDG target | Indicator |
|---|---|
| 4.3 / 4.5 | Share of affordability-related decisions that include an equity impact review |
| 16.7 | Number of decisions where student representatives used a brief in consultation |
| 16.6 | Share of major student-facing decisions with a published rationale that cites the impact review |
| 10.2 | Mitigations adopted for flagged groups |

---

## 27. Local development setup

### Prerequisites

- Python 3.12+ and [uv](https://docs.astral.sh/uv/)
- Node.js 22+ and [Bun](https://bun.sh/)
- MongoDB (local `mongod` or Atlas)
- An OpenAI-compatible LLM endpoint (default: a local model served by `mlx_lm.server` on port 8080, or any hosted API)

### Steps

```bash
git clone https://github.com/Akshay-Yadav2/Simulacra-NYU.git
```

```bash
cd Simulacra-NYU/backend && cp ../.env.example .env && uv sync
```

```bash
cd ../frontend && bun install
```

Edit `backend/.env`:

```env
MONGODB_URI=mongodb://127.0.0.1:27017
MONGODB_DB=simulacra_nyu
LLM_BASE_URL=http://127.0.0.1:8080/v1
LLM_MODEL=<your-model>
LLM_API_KEY=local
SWARM=true
ALLOWED_ORIGINS=http://localhost:3000
```

Run both servers from the repo root:

```bash
./run.sh
```

Open http://localhost:3000.

### Keeping in sync with the original project

```bash
git fetch upstream && git merge upstream/main
```

### Tests

```bash
cd backend && uv run pytest
```

```bash
cd frontend && bunx vitest run
```

---

## 28. Glossary

| Term | Meaning |
|---|---|
| **Agent** | A simulated student or staff member driven by an LLM with memory and relationships |
| **Persona** | The agent's fixed attributes (role, school, aid, visa status, schedule) |
| **Stance** | An agent's support (+1) or opposition (−1) to the decision |
| **Round** | One simulated step (~1 week of campus time) |
| **Phase** | A group of 5 rounds: Announcement, Adjustment, New normal |
| **CWI** | Campus Wellbeing Index, a weighted composite of six indicators |
| **Equity gap** | A group's change in an indicator minus the campus change |
| **Flag** | An equity gap above threshold in the harmful direction with enough agents |
| **Variant** | The same decision with different parameters, run on the same seeded population |
| **Mitigation** | A change added mid-run to reduce harm (e.g. hardship grant) |
| **Fallback** | A rule-based agent reaction used when the LLM call fails or times out |
| **Decision brief** | The exportable report summarising impact, flags, objections and mitigations |

---

## 29. References and credits

### Base project

This project is a fork of **Simulacra** by the original YHack 2026 team ([vanshm2703/Simulacra](https://github.com/vanshm2703/Simulacra)). The simulation engine, pixel-art renderer, multiplayer city mode and much of the infrastructure described above come from that work.

> **Licence note:** The upstream README shows an MIT badge, but the repository does not currently contain a `LICENSE` file. Before any production or institutional use, confirm the licence with the original authors and add the licence file with their permission.

### Research

- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., and Bernstein, M. S. (2023). *Generative Agents: Interactive Simulacra of Human Behavior.* UIST 2023. [arXiv:2304.03442](https://arxiv.org/abs/2304.03442)
- Peralta, A. F., Kertész, J., and Iñiguez, G. (2022). *Opinion dynamics in social networks: From models to data.* [arXiv:2201.01322](https://arxiv.org/abs/2201.01322)
- Deffuant, G., Neau, D., Amblard, F., and Weisbuch, G. (2000). *Mixing beliefs among interacting agents.* Advances in Complex Systems, 3.
- Baumann, F., Lorenz-Spreen, P., Sokolov, I. M., and Starnini, M. (2020). *Modeling echo chambers and polarization dynamics in social networks.* Physical Review Letters, 124.

### Policy and data

- United Nations, *Transforming our world: the 2030 Agenda for Sustainable Development*, Goals 3, 4, 10, 11 and 16.
- U.S. Department of Education, Family Educational Rights and Privacy Act (FERPA).
- NYU Common Data Set; IPEDS; IIE Open Doors (for aggregate calibration).
