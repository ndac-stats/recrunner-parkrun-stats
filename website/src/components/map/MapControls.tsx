import type { MapSettings } from "./types";

interface Props {
    settings: MapSettings;
    onChange: (settings: MapSettings) => void;
}

export default function MapControls({
    settings,
    onChange
}: Props) {

    const toggle = (key: keyof MapSettings) => {
        onChange({
            ...settings,
            [key]: !settings[key]
        });
    };

    return (
        <div className="map-controls">

            <h3>Map layers</h3>

            <label>
                <input
                    type="checkbox"
                    checked={settings.showVisited}
                    onChange={() => toggle("showVisited")}
                />
                <span className="legend-dot visited" />
                Events visited
            </label>

            <label>
                <input
                    type="checkbox"
                    checked={settings.showYellowTop}
                    onChange={() => toggle("showYellowTop")}
                />
                <span className="legend-dot yellow" />
                Yellow-shirt events
            </label>

            <hr />

            <h3>Map information</h3>

            <label>
                <input
                    type="checkbox"
                    checked={settings.showEventNames}
                    onChange={() => toggle("showEventNames")}
                />
                Event names
            </label>

            <label>
                <input
                    type="checkbox"
                    checked={settings.showVisitCounts}
                    onChange={() => toggle("showVisitCounts")}
                />
                Visit counts
            </label>

        </div>
    );
}