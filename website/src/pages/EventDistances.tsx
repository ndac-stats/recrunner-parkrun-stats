import eventStats from '../data/statistics/event_distances.json';


type EventStat = {
    event_id: number;
    event: string;
    event_name: string;
    event_long_name: string;
    event_location: string;
    country_code: number;
    series_id: number;
    latitude: number;
    longitude: number;
    state: string | null;
    country: string;
    completed: boolean;
    yellow_top: boolean;
    distance_km: number;
};

type Objective = "nendy" | "fendy" | "fed";
type Category = "yellow" | "all";
type Region = "australia" | "international";

const eventData = eventStats as Record<string, EventStat>;

const objectives: {
    id: Objective;
    title: string;
    subtitle: string;
    description: string;
    icon: string;
    color: string;
}[] = [
        {
            id: "nendy",
            title: "NENDY",
            subtitle: "Nearest Event Not Done Yet",
            description: "The closest parkrun still to complete.",
            icon: "📍",
            color: "blue",
        },
        {
            id: "fendy",
            title: "FENDY",
            subtitle: "Furthest Event Not Done Yet",
            description: "The furthest parkrun still to complete.",
            icon: "🌏",
            color: "orange",
        },
        {
            id: "fed",
            title: "FED",
            subtitle: "Furthest Event Done",
            description: "The furthest parkrun already completed.",
            icon: "🏅",
            color: "green",
        },
    ];

const categories: {
    id: Category;
    title: string;
    description: string;
}[] = [
        {
            id: "yellow",
            title: "Yellow Top",
            description: "Only considering results where the yellow top needs to be worn.",
        },
        {
            id: "all",
            title: "All Events",
            description: "No yellow-top requirement.",
        },
    ];

const regions: {
    id: Region;
    title: string;
}[] = [
        { id: "australia", title: "Australia" },
        { id: "international", title: "International" },
    ];

function getStatistic(
    objective: Objective,
    category: Category,
    region: Region
): EventStat | undefined {
    const key = `${objective}_${category}_${region}`;
    return eventData[key];
}

function formatDistance(km: number) {
    return `${km.toLocaleString("en-AU", {
        maximumFractionDigits: 1,
    })} km`;
}

function formatCountry(country: string) {
    return country
        .replaceAll("_", " ")
        .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function EventCard({
    event,
}: {
    event: EventStat;
    category: Category;
}) {
    return (
        <div className="event-card">
            <div className="event-card-top">
                <div>
                    <span className="event-label">TARGET EVENT</span>
                    <h3>{event.event}</h3>
                    <p>{event.event_long_name}</p>
                </div>
            </div>

            <div className="distance-display">
                <span>Distance</span>
                <strong>{formatDistance(event.distance_km)}</strong>
            </div>

            <div className="event-meta">
                <div>
                    <span>Country</span>
                    <strong>{formatCountry(event.country)}</strong>
                </div>

                <div>
                    <span>State</span>
                    <strong>{event.state || "—"}</strong>
                </div>

                <div>
                    <span>Location</span>
                    <strong>{event.event_location || event.event}</strong>
                </div>
            </div>

            <div className="event-footer">
                <span>
                    {event.completed ? "✓ Completed" : "○ Not completed"}
                </span>
            </div>
        </div>
    );
}

function ObjectiveSection({
    objective,
}: {
    objective: (typeof objectives)[number];
}) {
    return (
        <section className={`objective-section ${objective.color}`}>
            <div className="objective-heading">
                <div className="objective-icon">{objective.icon}</div>

                <div>
                    <h2>{objective.title}</h2>
                    <h3>{objective.subtitle}</h3>
                    <p>{objective.description}</p>
                </div>
            </div>

            {categories.map((category) => (
                <div className="category-section" key={category.id}>
                    <div className="category-heading">
                        <div>
                            <h3>{category.title}</h3>
                            <p>{category.description}</p>
                        </div>
                    </div>

                    <div className="region-grid">
                        {regions.map((region) => {
                            const event = getStatistic(
                                objective.id,
                                category.id,
                                region.id
                            );

                            return (
                                <div className="region-column" key={region.id}>
                                    <div className="region-heading">
                                        <span>
                                            {region.id === "australia" ? "🇦🇺" : "🌐"}
                                        </span>
                                        <h4>{region.title}</h4>
                                    </div>

                                    {event ? (
                                        <EventCard
                                            event={event}
                                            category={category.id}
                                        />
                                    ) : (
                                        <div className="missing-event">
                                            No statistic available
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </div>
            ))}
        </section>
    );
}

export default function EventDistances() {

    return (
        <>
            <div className="page-heading">
                <div>
                    <h1>Event Distances</h1>
                    <p>
                        Nearest Event Not Done Yet (NENDY), Furthest Event Not Done Yet (FENDY) and Furthest Event Done (FED)
                    </p>
                </div>
            </div>

            <div className="objective-list">
                {objectives.map((objective) => (
                    <ObjectiveSection
                        key={objective.id}
                        objective={objective}
                    />
                ))}
            </div>

        </>
    );
}