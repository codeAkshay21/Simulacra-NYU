// Mirrors backend/models/campus.py and backend/models/campus_run.py.

export const INDICATORS = [
  "financial_stress",
  "academic_risk",
  "wellbeing",
  "belonging",
  "trust_in_admin",
  "intent_to_leave",
] as const;
export type Indicator = (typeof INDICATORS)[number];
export type Indicators = Record<Indicator, number>;
export type IndicatorDelta = Partial<Record<Indicator | "cwi", number>>;

export const HIGHER_IS_WORSE: ReadonlySet<Indicator> = new Set([
  "financial_stress",
  "academic_risk",
  "intent_to_leave",
]);

export const INDICATOR_LABEL: Record<Indicator, string> = {
  financial_stress: "Financial stress",
  academic_risk: "Academic risk",
  wellbeing: "Wellbeing",
  belonging: "Belonging",
  trust_in_admin: "Trust in admin",
  intent_to_leave: "Intent to leave",
};

export type EquityGroup =
  | "low_income"
  | "first_gen"
  | "international"
  | "commuter"
  | "disability_registered"
  | "working_student"
  | "caregiver"
  | "student_athlete"
  | "campus_resident";

export const GROUP_LABEL: Record<EquityGroup, string> = {
  low_income: "Low-income",
  first_gen: "First-gen",
  international: "International",
  commuter: "Commuter",
  disability_registered: "Disability-registered",
  working_student: "Working (15h+)",
  caregiver: "Caregiver",
  student_athlete: "Student athlete",
  campus_resident: "Campus resident",
};

export type LocationKind =
  | "residence"
  | "academic"
  | "library"
  | "dining"
  | "makerspace"
  | "services"
  | "green"
  | "transit"
  | "street";

export type FacilityRole =
  | "residence"
  | "lectures"
  | "library"
  | "labs"
  | "commons"
  | "dining"
  | "services"
  | "events"
  | "studios"
  | "transit"
  | "offcampus";

export interface CampusLocation {
  id: string;
  name: string;
  short: string;
  kind: LocationKind;
  role: FacilityRole | null;
  landmark: "fountain" | "arch" | "highline" | null;
  x: number;
  y: number;
  w: number;
  h: number;
  blurb: string;
}

export interface Road {
  name: string;
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface CampusMapData {
  campus_id: string;
  width: number;
  height: number;
  locations: CampusLocation[];
  roads: Road[];
  note: string;
  theme: "city" | "desert";
}

export interface CampusPreset {
  id: string;
  name: string;
  population_model: string;
  calibration: "illustrative";
  population_note: string;
  tagline: string;
}

export interface ScenarioPreset {
  id: string;
  title: string;
  description: string;
  objective: string;
  groups: EquityGroup[];
  indicators: Indicator[];
  facility_id: string | null;
  illustrative: true;
}

export interface StudentAgent {
  id: string;
  name: string;
  school: string;
  year: "first_year" | "sophomore" | "junior" | "senior";
  role: string;
  income_band: "low" | "middle" | "high";
  aid_status: string;
  housing: "nyu_residence" | "off_campus_shared" | "family_home";
  first_gen: boolean;
  international: boolean;
  commuter: boolean;
  disability_registered: boolean;
  caregiver: boolean;
  student_athlete: boolean;
  works_hours_per_week: number;
  indicators: Indicators;
}

export type Mood =
  | "thriving"
  | "content"
  | "uneasy"
  | "stressed"
  | "upset"
  | "furious";

export type EventType =
  | "move"
  | "chat"
  | "protest"
  | "seek_help"
  | "adjust_finances"
  | "academic_change"
  | "organise"
  | "publish"
  | "admin_response";

export interface CampusEvent {
  type: EventType;
  student_id: string | null;
  location_id: string;
  text: string;
  target_id: string | null;
}

export interface StudentState {
  indicators: Indicators;
  stance: number;
  mood: Mood;
  aware: boolean;
  location_id: string;
}

export interface CampusSnapshot {
  indicators: Indicators;
  cwi: number;
  stance: number;
  aware: number;
  protesting: number;
}

export interface CampusWeek {
  week: number;
  phase: "announcement" | "adjustment" | "settling";
  headline: string;
  events: CampusEvent[];
  students: Record<string, StudentState>;
  campus: CampusSnapshot;
}

export interface GroupImpact {
  group: EquityGroup;
  n: number;
  status: "evaluated" | "insufficient_sample";
  delta: IndicatorDelta | null;
  gap: IndicatorDelta | null;
  flagged_indicators: Indicator[];
}

export interface DecisionBrief {
  headline: string;
  cwi_change: number;
  support_share: number;
  oppose_share: number;
  most_affected: EquityGroup[];
  most_helped: EquityGroup[];
  objections: string[];
  mitigations: string[];
  caveat: string;
}

export interface ResolvedDecision {
  preset_id: string | null;
  title: string;
  description: string;
  facility_id: string;
  source: "preset" | "keywords";
  profile: { controversy: number; channels: string[] };
}

export interface CampusRun {
  campus: CampusPreset;
  map: CampusMapData;
  decision: ResolvedDecision;
  seed: number;
  students: StudentAgent[];
  homes: Record<string, string>;
  baseline: CampusSnapshot;
  weeks: CampusWeek[];
  report: { campus_delta: IndicatorDelta; groups: GroupImpact[] };
  brief: DecisionBrief;
}

export interface CampusRunRequest {
  campus_id?: string;
  decision: {
    preset_id?: string;
    title?: string;
    description?: string;
    facility_id?: string;
  };
  seed?: number;
  count?: number;
  weeks?: number;
}
