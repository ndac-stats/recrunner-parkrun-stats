export interface Athlete {
  parkrun_id: string;
  first_name: string;
  last_name: string;
  display_name: string;
  gender: string;
  parkrun_join_date: string;
  active: boolean;
}

export interface ParkrunResult {
  id: string;
  athlete: string;
  athleteId?: string;
  event: string;
  date: string;
  runNumber?: number;
  position?: number;
  time?: string;
  timeSeconds?: number;
  ageGrade?: number;
  pb?: boolean;
  raw: Record<string, unknown>;
}

export interface Milestone {
  id: string;
  athlete: string;
  athleteId?: string;
  value: number;
}

export interface EventFeature {
  id: number;
  geometry: {
    coordinates: [number, number];
  };
  properties: {
    eventname: string;
    EventLongName: string;
    EventShortName: string;
    countrycode: number;
  };
}
