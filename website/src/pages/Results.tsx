import { useMemo, useState } from 'react';
import { Search, X } from 'lucide-react';

import type { ParkrunResult } from '../types';
import { formatDate } from '../lib/utils';
import { Empty } from '../components/Status';

export default function Results({ results }: { results: ParkrunResult[] }) {
  const [query, setQuery] = useState('');
  const [event, setEvent] = useState('all');
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [pbOnly, setPbOnly] = useState(false);
  const [page, setPage] = useState(1);

  const pageSize = 30;

  const events = useMemo(() => [...new Set(results.map(r => r.event).filter(Boolean))].sort(), [results]);

  const filtered = useMemo(() => {
    const searchTerm = query.trim().toLowerCase();

    return results
      .filter(result => {
        // Search across relevant fields
        const searchableFields = [
          result.athlete,
          result.event,
          result.time,
          result.position?.toString(),
          result.athleteId
        ];

        const matchesQuery =
          !searchTerm ||
          searchableFields.some(field =>
            String(field ?? '').toLowerCase().includes(searchTerm)
          );
      
        // Apply filters
        const matchesEvent =
          event === 'all' || result.event === event;

        const matchesDateRange =
          (!from || result.date >= from) &&
          (!to || result.date <= to);

        const matchesPb = !pbOnly || result.pb;

        return (
          matchesQuery &&
          matchesEvent &&
          matchesDateRange &&
          matchesPb
        );

      })
      // Sort newest first, then alphabetically by athlete
      .sort((a, b) =>
        b.date.localeCompare(a.date) ||
        a.athlete.localeCompare(b.athlete)
      );
  }, [results, query, event, from, to, pbOnly]);

  // Pagination
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));

  const startIndex = (page - 1) * pageSize;
  const endIndex = page * pageSize;

  const visible = filtered.slice(startIndex, endIndex);

  // Reset all filters
  function reset() {
    setQuery('');
    setEvent('all');
    setFrom('');
    setTo('');
    setPbOnly(false);
    setPage(1);
  }

  return (
  <>
    <div className="page-heading">
      <div>
        <p className="eyebrow">THE FULL HISTORY</p>
        <h1>Results explorer</h1>
        <p>
          Search, filter and explore every athlete result in the dataset.
        </p>
      </div>

      <div className="heading-icon">
        <Search size={34} />
      </div>
    </div>

    {/* Filters */}
    <section className="filter-panel">
      <label className="field search-field">
        <span>Search athlete, event or time</span>
        <div className="input-with-icon">
          <Search size={17} />
          <input
            id="searchParam"
            value={query}
            onChange={e => {
              setQuery(e.target.value);
              setPage(1);
            }}
            placeholder="e.g. Alex, Torrens, 24:30"
          />
        </div>
      </label>

      <label className="field">
        <span>Event</span>
        <select
          id="eventParam"
          value={event}
          onChange={e => {
            setEvent(e.target.value);
            setPage(1);
          }}
        >
          <option value="all">All events</option>
          {events.map(e => (
            <option key={e}>{e}</option>
          ))}
        </select>
      </label>

      <label className="field">
        <span>From</span>
        <input
          id="dateFromParam"
          type="date"
          value={from}
          onChange={e => {
            setFrom(e.target.value);
            setPage(1);
          }}
        />
      </label>

      <label className="field">
        <span>To</span>
        <input
          id="dateToParam"
          type="date"
          value={to}
          onChange={e => {
            setTo(e.target.value);
            setPage(1);
          }}
        />
      </label>

      <label className="check-field">
        <input
          id="pbParam"
          type="checkbox"
          checked={pbOnly}
          onChange={e => {
            setPbOnly(e.target.checked);
            setPage(1);
          }}
        />
        Personal bests only
      </label>

      <button className="text-button" onClick={reset}>
        <X size={15} />
        Clear filters
      </button>
    </section>

    {/* Results summary */}
    <div className="table-toolbar">
      <strong>
        {filtered.length.toLocaleString('en-AU')} results
      </strong>

      <span>
        Showing {filtered.length ? startIndex + 1 : 0}–
        {Math.min(endIndex, filtered.length)}
      </span>
    </div>

    {/* Results table */}
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Date</th>
            <th>Athlete</th>
            <th>Event</th>
            <th>Time</th>
            <th>Position</th>
            <th>Age grade</th>
            <th>PB</th>
          </tr>
        </thead>

        <tbody>
          {visible.map(result => (
            <tr key={result.id}>
              <td>{formatDate(result.date)}</td>

              <td className="athlete-cell">
                {result.athlete}
              </td>

              <td>{result.event || '—'}</td>

              <td className="time-cell">
                {result.time || '—'}
              </td>

              <td>{result.position ?? '—'}</td>

              <td>
                {result.ageGrade != null ? `${Number(result.ageGrade*100).toFixed(2)}%` : '—'}
              </td>

              <td>
                {result.pb
                  ? <span className="pb-badge">PB</span>
                  : '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {visible.length === 0 && <Empty />}
    </div>

    {/* Pagination */}
    {filtered.length > pageSize && (
      <div className="pagination">
        <button
          disabled={page === 1}
          onClick={() => setPage(page - 1)}
        >
          Previous
        </button>

        <span>
          Page {page} of {pages}
        </span>

        <button
          disabled={page === pages}
          onClick={() => setPage(page + 1)}
        >
          Next
        </button>
      </div>
    )}
  </>
);
}
