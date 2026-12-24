
import statistics from "../data/statistics/average_location.json";

type WeightedLocation = {
    latitude: number;
    longitude: number;
    nearest_event: string;
    nearest_distance_km: number;
};

type Statistics = {
    start_date: string | null;
    end_date: string | null;
    total_runs: number;
    unique_events: number;
    unique_countries: number;
    attendance_weighted: WeightedLocation;
    event_weighted: WeightedLocation;
};

const stats = statistics as Statistics;

const formatDistance = (value: number) =>
    value.toLocaleString("en-AU", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
    });

const formatLatitude = (value: number) =>
    `${Math.abs(value).toFixed(6)}° ${value < 0 ? "S" : "N"}`;

const formatLongitude = (value: number) =>
    `${Math.abs(value).toFixed(6)}° ${value < 0 ? "W" : "E"}`;

function LocationCard({
    title,
    subtitle,
    location,
    variant,
}: {
    title: string;
    subtitle: string;
    location: WeightedLocation;
    variant: "blue" | "purple";
}) {
    return (
        <div className={`location-card ${variant}`}>
            <div className="location-header">
                <div>
                    <div className="eyebrow">{subtitle}</div>
                    <h3>{title}</h3>
                </div>
                <div className="location-icon">◎</div>
            </div>

            <div className="distance">
                {formatDistance(location.nearest_distance_km)}
                <span> km</span>
            </div>

            <div className="nearest-event">
                <span className="status-dot" />
                Nearest event
                <strong>{location.nearest_event}</strong>
            </div>

            <div className="coordinates">
                <div>
                    <span>LATITUDE</span>
                    <strong>{formatLatitude(location.latitude)}</strong>
                </div>
                <div>
                    <span>LONGITUDE</span>
                    <strong>{formatLongitude(location.longitude)}</strong>
                </div>
            </div>
            <a className="maps-link"
                href={`https://www.google.com/maps/search/?api=1&query=${location.latitude},${location.longitude}`}
                target="_blank"
                rel="noopener noreferrer"
            >
                <span>↗</span> View coordinates in Google Maps
            </a>
        </div>
    );
}

export default function AverageLocation() {
    return (
        <>
            <div className="page-heading">
                <div>
                    <h1>Average Location</h1>
                    <p>
                        This average event location attended by recrunners.
                    </p>
                </div>
            </div>

            <section className="locations-grid">
                <LocationCard
                    title="Each event contributes to average for every visit"
                    subtitle="ATTENDANCE WEIGHTED"
                    location={stats.attendance_weighted}
                    variant="blue"
                />

                <LocationCard
                    title="Each event only counted once towards average"
                    subtitle="EVENT WEIGHTED"
                    location={stats.event_weighted}
                    variant="purple"
                />
            </section>
        </>
    );
}
