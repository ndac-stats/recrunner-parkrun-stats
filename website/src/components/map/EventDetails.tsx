import type { ParkrunMapEvent } from "./types";

interface Props {
    event: ParkrunMapEvent | null;
    onClose: () => void;
}

export default function EventDetails({
    event,
    onClose
}: Props) {

    if (!event) return null;

    return (
        <div className="event-details">

            <button
                className="close-button"
                onClick={onClose}
            >
                ×
            </button>

            <h2>{event.eventName}</h2>

            <div className="event-stats">

                <div>
                    <strong>{event.totalVisits}</strong>
                    <span>Total visits</span>
                </div>

                <div>
                    <strong>{event.uniqueVisitors}</strong>
                    <span>Unique visitors</span>
                </div>

                <div>
                    <strong>{event.yellowTopVisitorCount}</strong>
                    <span>Yellow-shirt visitors</span>
                </div>

            </div>

            <h3>Visitors</h3>

            {event.visitors.length === 0 ? (
                <p>No recorded visitors.</p>
            ) : (
                <ul>
                    {event.visitors.map(visitor => {

                        const woreYellow =
                            event.yellowTopVisitors.includes(visitor);

                        return (
                            <li key={visitor}>
                                {visitor}

                                {woreYellow && (
                                    <span className="yellow-badge">
                                        Yellow top
                                    </span>
                                )}
                            </li>
                        );
                    })}
                </ul>
            )}

            <h3>Yellow-shirt visitors</h3>

            {event.yellowTopVisitors.length === 0 ? (
                <p>No yellow-shirt visits recorded.</p>
            ) : (
                <ul>
                    {event.yellowTopVisitors.map(visitor => (
                        <li key={visitor}>{visitor}</li>
                    ))}
                </ul>
            )}

        </div>
    );
}