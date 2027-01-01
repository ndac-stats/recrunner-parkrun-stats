import type { ParkrunResult } from "../types";
import type {
    EventFeature,
    ParkrunMapEvent
} from "../components/map/types";

const normalise = (value: string) =>
    value
        .toLowerCase()
        .trim()
        .replace(/\s+/g, " ");

export function buildParkrunMapData(
    events: EventFeature[],
    results: ParkrunResult[],
    yellowTop: Record<string, string[]>,
    eventAliases: Record<string, string> = {}
): ParkrunMapEvent[] {

    // Build a lookup of result names to event names.
    const aliasLookup = new Map<string, string>();

    Object.entries(eventAliases).forEach(
        ([resultName, eventName]) => {
            aliasLookup.set(
                normalise(resultName),
                normalise(eventName)
            );
        }
    );

    // Group all results by event.
    const resultsByEvent = new Map<
        string,
        ParkrunResult[]
    >();

    results.forEach(result => {
        const eventName =
            aliasLookup.get(normalise(result.event)) ??
            normalise(result.event);

        const existing =
            resultsByEvent.get(eventName) ?? [];

        existing.push(result);

        resultsByEvent.set(eventName, existing);
    });

    // Index yellow-top data.
    const yellowTopLookup = new Map<
        string,
        string[]
    >();

    Object.entries(yellowTop).forEach(
        ([eventName, visitors]) => {
            yellowTopLookup.set(
                normalise(eventName),
                visitors
            );
        }
    );

    // Combine everything.
    return events.map(event => {

        const shortName =
            event.properties.EventShortName;

        const longName =
            event.properties.EventLongName;

        const matchingResults =
            resultsByEvent.get(normalise(shortName)) ??
            resultsByEvent.get(normalise(longName)) ??
            [];

        const visitors = [
            ...new Set(
                matchingResults.map(result => result.athlete)
            )
        ].sort();

        const yellowTopVisitors = [
            ...(yellowTopLookup.get(normalise(shortName)) ??
                yellowTopLookup.get(normalise(longName)) ??
                [])
        ].sort();

        return {
            id: event.id,
            eventName: longName,
            shortName,
            eventSlug: event.properties.eventname,

            coordinates: event.geometry.coordinates,

            totalVisits: matchingResults.length,
            uniqueVisitors: visitors.length,
            visitors,

            yellowTopVisitors,
            yellowTopVisitorCount:
                yellowTopVisitors.length,

            yellowTopVisits: 0
        };
    });
}