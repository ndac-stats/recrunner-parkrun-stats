
import type { ParkrunResult } from '../types';
import { getAthleteName } from './athletes';

import {
  asString,
  asBoolean,
  asNumber,
  parseDate,
  secondsFromTime,
  timeFromSeconds,
} from './utils';

/**
 * Extract result rows from supported source formats.
 *
 * Supports:
 * - A direct array of results.
 * - An object containing arrays keyed by parkrun event ID.
 */
function unwrap(payload: unknown): Record<string, unknown>[] {
  if (!payload || typeof payload !== 'object') {
    return [];
  }

  if (Array.isArray(payload)) {
    return payload as Record<string, unknown>[];
  }

  return Object.values(payload as Record<string, unknown>)
    .flatMap(value =>
      Array.isArray(value)
        ? value as Record<string, unknown>[]
        : []
    );
}

/**
 * Convert source result records into the application's standard format.
 *
 * Multiple source field names are supported to accommodate different
 * exports and historical data formats.
 */
export function normaliseResults(payload: unknown): ParkrunResult[] {
  return unwrap(payload)
    .map((row, index) => {
      const athleteId = asString(row["parkrun_id"]);
      const athlete = getAthleteName(athleteId);
      const date = parseDate(row["run_date"]);
      const resultId = `${athlete}-${date}-${index}`
      const event = asString(row["event"]);
      const runNumber = asNumber(row["run_number"]);
      const position = asNumber(row["position"]);
      const timeSeconds = asNumber(row["time_seconds"]) ?? 0;
      const time = timeFromSeconds(timeSeconds);
      const ageGrade = asNumber(row["age_grade"]);
      const pb = asBoolean(row["pb"]);

      return {
        id: resultId,
        athlete,
        athleteId: athleteId,
        event: event,
        date,
        runNumber: runNumber,
        position: position,
        time: time,
        timeSeconds: timeSeconds,
        ageGrade: ageGrade,
        pb: pb,
        // Keep the original record available for fields not yet mapped.
        raw: row,
      };
    })
    // Results without an identifiable athlete or date aren't useful
    // for the application's main result views.
    .filter(result => result.athlete && result.date);
}
