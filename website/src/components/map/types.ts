export interface ParkrunMapEvent {
    id: number;
    eventName: string;
    shortName: string;
    eventSlug: string;
    coordinates: [number, number];

    totalVisits: number;
    uniqueVisitors: number;
    visitors: string[];

    yellowTopVisitors: string[];
    yellowTopVisitorCount: number;

    yellowTopVisits: number;
}

export interface MapSettings {
    showVisited: boolean;
    showYellowTop: boolean;
    showEventNames: boolean;
    showVisitCounts: boolean;
}

export interface EventFeature {
    id: number;
    geometry: {
        type: "Point";
        coordinates: [number, number];
    };
    properties: {
        eventname: string;
        EventLongName: string;
        EventShortName: string;
        countrycode: number;
        EventLocation?: string;
    };
}

export interface SelectedEvent {
    event: ParkrunMapEvent;
}