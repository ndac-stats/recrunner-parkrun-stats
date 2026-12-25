import { useState } from 'react';
import {
  Award,
  MapPin,
  TrendingUp,
  Target,
  Search
} from 'lucide-react';

import pIndexData from '../data/statistics/p_index.json';

type PIndexContributor = {
  event: string;
  event_runs: number;
};

type NextPIndexEvent = {
  event: string;
  event_runs: number;
  runs_to_qualify: number;
};

const data = pIndexData as {
  p_index: number;
  p_index_contributors: PIndexContributor[];
  next_p_index_events: NextPIndexEvent[];
};

export default function PIndex() {
  const [search, setSearch] = useState('');

  const contributors = data.p_index_contributors;
  const nextEvents = data.next_p_index_events;

  const totalRuns = contributors.reduce(
    (total, event) => total + event.event_runs,
    0
  );

  const filteredContributors = contributors.filter(event =>
    event.event.toLowerCase().includes(search.toLowerCase())
  );

  const filteredNextEvents = nextEvents.filter(event =>
    event.event.toLowerCase().includes(search.toLowerCase())
  );

  const maxRuns = Math.max(
    ...contributors.map(event => event.event_runs)
  );

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>P Index</h1>
          <p>
            This is the highest number where you have done x parkrun x times
          </p>
        </div>
      </div>

      <div className="pindex-page">

        {/* Summary Cards */}
        <div className="pindex-summary">

          <div className="pindex-card primary">
            <div className="pindex-card-icon">
              <Award size={24} />
            </div>
            <div className="pindex-card-label">
              Current P Index
            </div>
            <div className="pindex-card-value">
              {data.p_index}
            </div>
            <div className="pindex-card-description">
              Qualifying events visited
            </div>
          </div>

          <div className="pindex-card">
            <div className="pindex-card-icon">
              <MapPin size={24} />
            </div>
            <div className="pindex-card-label">
              Qualifying Events
            </div>
            <div className="pindex-card-value">
              {contributors.length}
            </div>
            <div className="pindex-card-description">
              Events contributing to your P Index
            </div>
          </div>

          <div className="pindex-card">
            <div className="pindex-card-icon">
              <TrendingUp size={24} />
            </div>
            <div className="pindex-card-label">
              Total Event Runs
            </div>
            <div className="pindex-card-value">
              {totalRuns.toLocaleString()}
            </div>
            <div className="pindex-card-description">
              Runs across qualifying events
            </div>
          </div>

          <div className="pindex-card">
            <div className="pindex-card-icon">
              <Target size={24} />
            </div>
            <div className="pindex-card-label">
              Next Qualification
            </div>
            <div className="pindex-card-value">
              {Math.min(
                ...nextEvents.map(event => event.runs_to_qualify)
              )}
            </div>
            <div className="pindex-card-description">
              Runs to your next P Index event
            </div>
          </div>

        </div>

        {/* Search */}
        <div className="pindex-search">
          <Search size={18} />
          <input
            type="text"
            placeholder="Search parkrun events..."
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>

        {/* Qualifying Events */}
        <section className="pindex-section">
          <div className="section-heading">
            <div>
              <h2>P Index Contributors</h2>
              <p>
                Events where you have completed enough runs
                to contribute to your P Index.
              </p>
            </div>
            <span className="section-count">
              {filteredContributors.length} events
            </span>
          </div>

          <div className="pindex-table-wrapper">
            <table className="pindex-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Event</th>
                  <th>Event Runs</th>
                  <th>Contribution</th>
                </tr>
              </thead>

              <tbody>
                {filteredContributors.map((event, index) => (
                  <tr key={event.event}>
                    <td>{contributors.indexOf(event) + 1}</td>
                    <td>
                      <div className="event-name">
                        <MapPin size={15} />
                        {event.event}
                      </div>
                    </td>
                    <td className="number-cell">
                      {event.event_runs.toLocaleString()}
                    </td>
                    <td>
                      <div className="progress-container">
                        <div className="progress-track">
                          <div
                            className="progress-fill"
                            style={{
                              width: `${(event.event_runs / maxRuns) * 100}%`
                            }}
                          />
                        </div>
                        <span>
                          {((event.event_runs / totalRuns) * 100).toFixed(1)}%
                        </span>
                      </div>
                    </td>
                  </tr>
                ))}

                {filteredContributors.length === 0 && (
                  <tr>
                    <td colSpan={4} className="empty-state">
                      No matching events found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Next Qualifying Events */}
        <section className="pindex-section">
          <div className="section-heading">
            <div>
              <h2>Next P Index Events</h2>
              <p>
                Your closest opportunities to qualify
                for additional events.
              </p>
            </div>
            <span className="section-count">
              {filteredNextEvents.length} events
            </span>
          </div>

          <div className="next-events-grid">
            {filteredNextEvents.map(event => (
              <div className="next-event-card" key={event.event}>
                <div className="next-event-header">
                  <MapPin size={17} />
                  <h3>{event.event}</h3>
                </div>

                <div className="next-event-runs">
                  <strong>{event.runs_to_qualify}</strong>
                  <span>runs to qualify</span>
                </div>

                <div className="next-event-progress">
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{
                        width: `${Math.max(
                          0,
                          Math.min(100, (event.event_runs / 50) * 100)
                        )}%`
                      }}
                    />
                  </div>
                  <span>
                    {event.event_runs} current runs
                  </span>
                </div>
              </div>
            ))}

            {filteredNextEvents.length === 0 && (
              <p className="empty-state">
                No matching events found.
              </p>
            )}
          </div>
        </section>

      </div>
    </>
  );
}
