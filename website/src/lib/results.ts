
import type { ParkrunResult } from '../types';
import resultsData from '../data/results.json';

import { normaliseResults } from './normalise';

/**
 * Load and normalise the locally imported parkrun results.
 */
export function loadResults(): ParkrunResult[] {
  return normaliseResults(resultsData);
}
