import { useEffect, useMemo, useRef, useState } from 'react';
import { Search, X } from 'lucide-react';

import type { ParkrunResult } from '../types';
import { formatDate } from '../lib/utils';
import { Empty } from '../components/Status';
import { athleteMap, getAthleteGender } from '../lib/athletes';

export default function Results({ results }: { results: ParkrunResult[] }) {
  const [query, setQuery] = useState('');
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [pbOnly, setPbOnly] = useState(false);
  const [page, setPage] = useState(1);
  const [selectedEvents, setSelectedEvents] = useState<string[]>([]);
  const [eventSearch, setEventSearch] = useState('');
  const [eventDropdownOpen, setEventDropdownOpen] = useState(false);
  const [selectedGender, setSelectedGender] = useState('');

  const eventFilterRef = useRef<HTMLDivElement>(null);

  const pageSize = 30;

  const events = useMemo(() => [...new Set(results.map(r => r.event).filter(Boolean))].sort(), [results]);
  const filteredEvents = useMemo(() => {
    const search = eventSearch.trim().toLowerCase();

    return events.filter(event =>
      event.toLowerCase().includes(search)
    );
  }, [events, eventSearch]);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (
        eventFilterRef.current &&
        !eventFilterRef.current.contains(event.target as Node)
      ) {
        setEventDropdownOpen(false);
      }
    }

    document.addEventListener('mousedown', handleClickOutside);

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  function toggleEvent(event: string) {
    setSelectedEvents(current =>
      current.includes(event)
        ? current.filter(e => e !== event)
        : [...current, event]
    );

    setPage(1);
  }

  function selectAllEvents() {
    setSelectedEvents(events);
    setPage(1);
  }

  function clearEvents() {
    setSelectedEvents([]);
    setPage(1);
  }

  const filtered = useMemo(() => {
    const searchTerm = query.trim().toLowerCase();


    return results
      .filter(result => {
        const athlete = athleteMap.get(result.athleteId || "");
        const gender = athlete?.gender;

        // Search across relevant fields
        const searchableFields = [
          result.athlete,
          result.event,
          result.time,
          result.position?.toString(),
          result.athleteId,
          athlete?.gender
        ];

        const matchesQuery =
          !searchTerm ||
          searchableFields.some(field =>
            String(field ?? '').toLowerCase().includes(searchTerm)
          );

        // Apply filters
        const matchesEvent = selectedEvents.length === 0 ||
          selectedEvents.includes(result.event);

        const matchesDateRange =
          (!from || result.date >= from) &&
          (!to || result.date <= to);

        const matchesPb = !pbOnly || result.pb;

        const matchesGender =
          !selectedGender ||
          gender?.toLowerCase() === selectedGender.toLowerCase();

        return (
          matchesQuery &&
          matchesEvent &&
          matchesDateRange &&
          matchesPb &&
          matchesGender
        );

      })
      // Sort newest first, then alphabetically by athlete
      .sort((a, b) => {
        const [dayA, monthA, yearA] = a.date.split('/').map(Number);;
        const [dayB, monthB, yearB] = b.date.split('/').map(Number);;

        const dateA = new Date(yearA, monthA - 1, dayA);
        const dateB = new Date(yearB, monthB - 1, dayB);

        return (dateB.getTime() - dateA.getTime()) ||
          a.athlete.localeCompare(b.athlete);
      });
  }, [results, query, selectedEvents, from, to, pbOnly, selectedGender, athleteMap]);

  // Pagination
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));

  const startIndex = (page - 1) * pageSize;
  const endIndex = page * pageSize;

  const visible = filtered.slice(startIndex, endIndex);

  // Reset all filters
  function reset() {
    setQuery('');
    setSelectedEvents([]);
    setEventSearch('');
    setEventDropdownOpen(false);
    setFrom('');
    setTo('');
    setPbOnly(false);
    setPage(1);
    setSelectedGender('');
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

        <div className="field event-filter" ref={eventFilterRef}>
          <span>Event locations</span>

          <button
            type="button"
            className="event-select-trigger"
            onClick={() => setEventDropdownOpen(open => !open)}
          >
            <span>
              {selectedEvents.length === 0
                ? 'All events'
                : `${selectedEvents.length} event${selectedEvents.length === 1 ? '' : 's'} selected`}
            </span>

            <span className="dropdown-arrow">
              {eventDropdownOpen ? '▲' : '▼'}
            </span>
          </button>

          {eventDropdownOpen && (
            <div className="event-dropdown">
              <div className="event-search">
                <Search size={16} />

                <input
                  type="text"
                  placeholder="Search locations..."
                  value={eventSearch}
                  onChange={e => setEventSearch(e.target.value)}
                  autoFocus
                />
              </div>

              <div className="event-dropdown-actions">
                <button type="button" onClick={selectAllEvents}>
                  Select all
                </button>

                <button type="button" onClick={clearEvents}>
                  Clear
                </button>
              </div>

              <div className="event-options">
                {filteredEvents.map(eventName => (
                  <label key={eventName} className="event-option">
                    <input
                      type="checkbox"
                      checked={selectedEvents.includes(eventName)}
                      onChange={() => toggleEvent(eventName)}
                    />

                    <span>{eventName}</span>
                  </label>
                ))}

                {filteredEvents.length === 0 && (
                  <p className="event-no-results">
                    No matching locations found.
                  </p>
                )}
              </div>
            </div>
          )}

          {selectedEvents.length > 0 && (
            <div className="selected-event-chips">
              {selectedEvents.map(eventName => (
                <button
                  key={eventName}
                  type="button"
                  className="event-chip"
                  onClick={() => toggleEvent(eventName)}
                >
                  {eventName}
                  <X size={13} />
                </button>
              ))}
            </div>
          )}
        </div>


        <label className="field">
          <span>Gender</span>
          <select
            value={selectedGender}
            onChange={e => {
              setSelectedGender(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All genders</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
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
              <th>Gender</th>
              <th>Event</th>
              <th>Time</th>
              <th>Position</th>
              <th>Age grade</th>
              <th>PB</th>
            </tr>
          </thead>

          <tbody>
            {visible.map(result => {
              const athlete = athleteMap.get(result.athleteId || "");

              return (
                <tr key={result.id}>
                  <td>{formatDate(result.date)}</td>

                  <td className="athlete-cell">
                    {result.athlete}
                  </td>

                  <td>{athlete?.gender || '—'}</td>

                  <td>{result.event || '—'}</td>

                  <td className="time-cell">
                    {result.time || '—'}
                  </td>

                  <td>{result.position ?? '—'}</td>

                  <td>
                    {result.ageGrade != null
                      ? `${Number(result.ageGrade * 100).toFixed(2)}%`
                      : '—'}
                  </td>

                  <td>
                    {result.pb
                      ? <span className="pb-badge">PB</span>
                      : '—'}
                  </td>
                </tr>
              );
            })}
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
