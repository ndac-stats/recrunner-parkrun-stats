
import athletesData from '../data/athletes.json';
import type { Athlete } from '../types';

// Build an index once rather than searching the athlete list for every result.
export const athleteMap = new Map<string, Athlete>(
  athletesData.runners.map((athlete: Athlete) => [
    athlete.parkrun_id,
    athlete,
  ])
);

/**
 * Resolve a parkrun athlete ID to their display name.
 * Falls back to the ID when the athlete is not in the dataset.
 */
export function getAthleteName(parkrunId: string): string {
  return athleteMap.get(parkrunId)?.display_name || parkrunId;
}

export function getAthleteGender(parkrunId: string): string {
  return athleteMap.get(parkrunId)?.gender || "-";
}