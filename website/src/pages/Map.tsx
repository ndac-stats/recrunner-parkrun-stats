import ParkrunVoronoiMap from "../components/map/ParkrunVoronoiMap";

import eventsData from "../data/events.json";
import yellowTopData from "../data/yellow-tops.json";

import type { ParkrunResult } from "../types";
import type { EventFeature } from "../components/map/types";

interface Props {
  results: ParkrunResult[];
}

export default function ParkrunMapPage({
  results
}: Props) {

  // @ts-ignore
  const events = eventsData.events.features as EventFeature[];

  return (
    <ParkrunVoronoiMap
      events={events}
      results={results}
      yellowTop={yellowTopData}
      eventAliases={{
        "Wimmera River, Horsham": "Wimmera River"
      }}
    />
  );
}