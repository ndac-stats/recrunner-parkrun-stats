import averageFinisherData from '../data/statistics/average_finisher.json';

interface AverageFinisherStats {
  start_date: string | null;
  end_date: string | null;
  events: number[] | null;
  mean_finish_position: number;
  median_finish_position: number;
  mode_finish_positions: number[];
  mode_position_count: number;
  mean_finish_time: number;
  median_finish_time: number;
  mode_finish_times: number[];
  mode_time_count: number;
}

const data = averageFinisherData as AverageFinisherStats;

const formatTime = (seconds: number) => {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);

  return `${mins}:${String(secs).padStart(2, "0")}`;
};

const formatPosition = (position: number) =>
  position.toFixed(2);

const StatCard = ({
  label,
  value
}: {
  label: string;
  value: string;
}) => (
  <div className="stat-card">
    <p className="stat-label">{label}</p>
    <h2>{value}</h2>
  </div>
);

function getOrdinal(position: number) {
  if (position % 100 >= 11 && position % 100 <= 13) {
    return "th";
  }

  switch (position % 10) {
    case 1: return "st";
    case 2: return "nd";
    case 3: return "rd";
    default: return "th";
  }
}

export default function AverageFinisher() {
    return (
        <>
            <div className="page-heading">
                <div>
                    <h1>Average Finisher</h1>
                    <p>
                        Average finish position and times for recrunners.
                    </p>
                </div>
            </div>

            <section className="stats-grid">
                <StatCard
                label="Mean Finish Position"
                value={formatPosition(data.mean_finish_position)}
                />

                <StatCard
                label="Median Finish Position"
                value={String(data.median_finish_position)}
                />

                <StatCard
                label="Mean Finish Time"
                value={formatTime(data.mean_finish_time)}
                />

                <StatCard
                label="Median Finish Time"
                value={formatTime(data.median_finish_time)}
                />
            </section>

            <section className="details-grid">
                <div className="details-card">
                <div className="card-heading">
                    <div>
                    <span className="eyebrow">POSITION</span>
                    <h3>Most Common Finish</h3>
                    </div>
                    <span className="icon">🏆</span>
                </div>

                {data.mode_finish_positions.map((position) => (
                    <div className="mode-result" key={position}>
                    <strong>{position}{getOrdinal(position)}</strong>
                    <span>
                        {data.mode_position_count} occurrences
                    </span>
                    </div>
                ))}

                <div className="progress-track">
                    <div className="progress-fill position-fill" />
                </div>
                </div>

                <div className="details-card">
                <div className="card-heading">
                    <div>
                    <span className="eyebrow">COMPLETION TIME</span>
                    <h3>Most Common Time</h3>
                    </div>
                    <span className="icon">⏱️</span>
                </div>

                {data.mode_finish_times.map((time) => (
                    <div className="mode-result" key={time}>
                    <strong>{formatTime(time)}</strong>
                    <span>
                        {data.mode_time_count} occurrences
                    </span>
                    </div>
                ))}

                <div className="progress-track">
                    <div className="progress-fill time-fill" />
                </div>
                </div>
            </section>
        </>
    );
}