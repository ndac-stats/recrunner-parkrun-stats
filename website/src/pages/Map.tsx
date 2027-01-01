import ParkrunVoronoiMap from "../components/map/ParkrunVoronoiMap";

import eventsData from "../data/events.json";
import yellowTopData from "../data/yellow-tops.json";

import type { ParkrunResult } from "../types";

interface Props {
  results: ParkrunResult[];
}

export default function ParkrunMapPage({
  results
}: Props) {

  return (
    <ParkrunVoronoiMap
      events={eventsData.events.features}
      results={results}
      yellowTop={yellowTopData}
      eventAliases={{
        "Wimmera River, Horsham": "Wimmera River"
      }}
    />
  );
}