import {
    useMemo,
    useState
} from "react";

import {
    geoEqualEarth,
    geoPath,
    geoGraticule10
} from "d3-geo";

import {
    useRef,
    useEffect
} from "react";

import {
    select
} from "d3-selection";

import {
    zoom,
    zoomIdentity,
    type ZoomTransform
} from "d3-zoom";

import "d3-selection";

import { Delaunay } from "d3-delaunay";

import { feature } from "topojson-client";

import worldData from "world-atlas/countries-110m.json";

import MapControls from "./MapControls";
import EventDetails from "./EventDetails";

import type {
    MapSettings,
    ParkrunMapEvent,
    EventFeature
} from "./types";

import type { ParkrunResult } from "../../types";

import { buildParkrunMapData } from "../../lib/buildParkrunMapData";


interface Props {
    results: ParkrunResult[];
    events: EventFeature[];
    yellowTop: Record<string, string[]>;
    eventAliases?: Record<string, string>;
}

const WIDTH = 1200;
const HEIGHT = 650;

export default function ParkrunVoronoiMap({
    results,
    events,
    yellowTop,
    eventAliases = {}
}: Props) {

    const [settings, setSettings] =
        useState<MapSettings>({
            showVisited: true,
            showYellowTop: true,
            showEventNames: false,
            showVisitCounts: false
        });

    const [selectedEvent, setSelectedEvent] =
        useState<ParkrunMapEvent | null>(null);

    const [search, setSearch] = useState("");

    // zoom functionality
    const svgRef = useRef<SVGSVGElement>(null);

    const [transform, setTransform] =
        useState<ZoomTransform>(zoomIdentity);

    useEffect(() => {
        if (!svgRef.current) return;

        const svg = select(svgRef.current);

        const zoomBehaviour = zoom<SVGSVGElement, unknown>()
            .scaleExtent([1, 100])
            .translateExtent([
                [-WIDTH, -HEIGHT],
                [WIDTH * 2, HEIGHT * 2]
            ])
            .on("zoom", event => {
                setTransform(event.transform);
            });

        svg.call(zoomBehaviour);

        return () => {
            svg.on(".zoom", null);
        };

    }, []);

    // Build combined event data.
    const mapEvents = useMemo(
        () => buildParkrunMapData(
            events,
            results,
            yellowTop,
            eventAliases
        ),
        [events, results, yellowTop, eventAliases]
    );

    // Create global projection.
    const projection = useMemo(
        () => geoEqualEarth()
            .fitExtent(
                [
                    [20, 20],
                    [WIDTH - 20, HEIGHT - 20]
                ],
                {
                    type: "Sphere"
                }
            ),
        []
    );

    const pathGenerator = useMemo(
        () => geoPath(projection),
        [projection]
    );

    // Convert event coordinates into projected points.
    const projectedEvents = useMemo(
        () => mapEvents.map(event => {
            const projected =
                projection(event.coordinates);

            return {
                event,
                x: projected?.[0] ?? 0,
                y: projected?.[1] ?? 0
            };
        }),
        [mapEvents, projection]
    );

    // Generate Voronoi polygons.
    const voronoiCells = useMemo(() => {

        if (projectedEvents.length < 3) return [];

        const points = projectedEvents.map(
            point => [point.x, point.y] as [number, number]
        );

        const delaunay = Delaunay.from(points);

        const voronoi = delaunay.voronoi([
            0,
            0,
            WIDTH,
            HEIGHT
        ]);

        return projectedEvents.map(
            (point, index) => ({
                ...point,
                path: voronoi.renderCell(index)
            })
        );

    }, [projectedEvents]);

    // World geography.
    const world = useMemo(() => {

        const topology = worldData as any;

        return feature(
            topology,
            topology.objects.countries
        );

    }, []);

    // Search events.
    const filteredEvents = useMemo(
        () => mapEvents.filter(event =>
            event.eventName
                .toLowerCase()
                .includes(search.toLowerCase()) ||
            event.shortName
                .toLowerCase()
                .includes(search.toLowerCase())
        ),
        [mapEvents, search]
    );

    const getCellColour = (
        event: ParkrunMapEvent
    ) => {

        const visited =
            event.totalVisits > 0;

        const yellow =
            event.yellowTopVisitorCount > 0;

        if (
            settings.showYellowTop &&
            yellow
        ) {
            return "#facc15";
        }

        if (
            settings.showVisited &&
            visited
        ) {
            return "#3b82f6";
        }

        return "#343a46";
    };

    const isVisible = (
        event: ParkrunMapEvent
    ) => {

        const visited =
            settings.showVisited &&
            event.totalVisits > 0;

        const yellow =
            settings.showYellowTop &&
            event.yellowTopVisitorCount > 0;

        return visited || yellow;
    };

    const handleEventSearch = (
        event: ParkrunMapEvent
    ) => {
        setSelectedEvent(event);
    };

    return (
        <div className="parkrun-map-container">

            <div className="map-header">

                <div>
                    <h1>Parkrun Explorer</h1>
                    <p>
                        Explore club parkrun visits around the world
                    </p>
                </div>

                <input
                    className="event-search"
                    type="search"
                    placeholder="Search parkrun events..."
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                />

            </div>

            <div className="map-layout">

                <div className="map-sidebar">

                    <MapControls
                        settings={settings}
                        onChange={setSettings}
                    />

                    {search && (
                        <div className="search-results">

                            <h3>Search results</h3>

                            {filteredEvents.slice(0, 20).map(event => (
                                <button
                                    key={event.id}
                                    onClick={() => handleEventSearch(event)}
                                >
                                    {event.eventName}
                                </button>
                            ))}

                            {filteredEvents.length === 0 && (
                                <p>No events found.</p>
                            )}

                        </div>
                    )}

                </div>

                <div className="map-content">

                    <svg
                        ref={svgRef}
                        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
                        className="parkrun-map"
                    >

                        {/* Ocean background */}
                        <rect
                            width={WIDTH}
                            height={HEIGHT}
                            fill="#101923"
                        />

                        <g transform={transform.toString()}>

                            {/* Graticule */}
                            <path
                                d={pathGenerator(geoGraticule10()) ?? ""}
                                fill="none"
                                stroke="#263746"
                                strokeWidth={0.5 / transform.k}
                            />

                            {/* Country outlines */}
                            <path
                                d={pathGenerator(world) ?? ""}
                                fill="#1d2a35"
                                stroke="#53616c"
                                strokeWidth={0.5 / transform.k}
                            />

                            {/* Voronoi cells */}
                            {voronoiCells.map(cell => {

                                const event = cell.event;

                                return (
                                    <path
                                        key={event.id}
                                        d={cell.path}
                                        fill={getCellColour(event)}
                                        fillOpacity={
                                            isVisible(event) ? 0.65 : 0.12
                                        }
                                        stroke="#77838d"
                                        strokeWidth={5 / transform.k}
                                        onClick={() =>
                                            setSelectedEvent(event)
                                        }
                                        className="voronoi-cell"
                                    >
                                        <title>
                                            {event.eventName}
                                            {"\n"}
                                            Visits: {event.totalVisits}
                                            {"\n"}
                                            Visitors: {event.uniqueVisitors}
                                            {"\n"}
                                            Yellow-shirt visitors:{" "}
                                            {event.yellowTopVisitorCount}
                                        </title>
                                    </path>
                                );
                            })}

                            {/* Event markers */}
                            {projectedEvents.map(point => {

                                const event = point.event;

                                return (
                                    <g
                                        key={event.id}
                                        className="event-marker"
                                        onClick={() =>
                                            setSelectedEvent(event)
                                        }
                                    >

                                        <circle
                                            cx={point.x}
                                            cy={point.y}
                                            r={2.5 / transform.k}
                                            fill={
                                                event.yellowTopVisitorCount > 0 &&
                                                    settings.showYellowTop
                                                    ? "#facc15"
                                                    : event.totalVisits > 0 &&
                                                        settings.showVisited
                                                        ? "#60a5fa"
                                                        : "#ffffff"
                                            }
                                            stroke="#101923"
                                            strokeWidth={0.5 / transform.k}
                                        />

                                        {settings.showEventNames && (
                                            <text
                                                x={point.x + 5}
                                                y={point.y - 5}
                                                fontSize={7 / transform.k}
                                                className="event-label"
                                            >
                                                {event.shortName}
                                            </text>
                                        )}

                                        {settings.showVisitCounts &&
                                            event.totalVisits > 0 && (
                                                <text
                                                    x={point.x + 5}
                                                    y={point.y + 10}
                                                    fontSize={7 / transform.k}
                                                    className="event-count"
                                                >
                                                    {event.totalVisits}
                                                </text>
                                            )}

                                    </g>
                                );
                            })}

                        </g>

                    </svg>

                    {selectedEvent && (
                        <EventDetails
                            event={selectedEvent}
                            onClose={() => setSelectedEvent(null)}
                        />
                    )}

                </div>

            </div>

        </div>
    );
}