import { useState } from 'react';
import {
    Award,
    MapPin,
    TrendingUp,
    Target,
    Search,
    ChevronDown,
    ChevronUp,
    CalendarCheck
} from 'lucide-react';

import wilsonData from '../data/statistics/wilson_index_event.json';

type WilsonBreakdown = {
    run_number: number;
    contributing_events: string[];
    number_of_events: number;
};

const data = wilsonData as {
    wilson_index: number;
    breakdown: WilsonBreakdown[];
};

export default function WilsonIndex() {
    const [search, setSearch] = useState('');
    const [expandedRuns, setExpandedRuns] = useState<number[]>([1]);
    const [selectedEvent, setSelectedEvent] = useState('');
    const [eventSearch, setEventSearch] = useState('');

    const breakdown = data.breakdown;

    const totalContributions = breakdown.reduce(
        (total, run) => total + run.number_of_events,
        0
    );

    const totalUniqueEvents = new Set(
        breakdown.flatMap(run => run.contributing_events)
    ).size;

    const filteredBreakdown = breakdown.map(run => ({
        ...run,
        contributing_events: run.contributing_events.filter(event =>
            event.toLowerCase().includes(search.toLowerCase())
        )
    }));

    // Build a unique list of all events
    const allEvents = Array.from(
        new Set(
            breakdown.flatMap(run => run.contributing_events)
        )
    ).sort((a, b) => a.localeCompare(b));

    // Events matching the Event Explorer search
    const filteredEvents = allEvents.filter(event =>
        event.toLowerCase().includes(eventSearch.toLowerCase())
    );

    // Find the selected event's run-number contributions
    const selectedEventRuns = breakdown.filter(run =>
        run.contributing_events.includes(selectedEvent)
    );

    const selectedEventCount = selectedEventRuns.length;

    const toggleRun = (runNumber: number) => {
        setExpandedRuns(current =>
            current.includes(runNumber)
                ? current.filter(number => number !== runNumber)
                : [...current, runNumber]
        );
    };

    const expandAll = () => {
        setExpandedRuns(breakdown.map(run => run.run_number));
    };

    const collapseAll = () => {
        setExpandedRuns([]);
    };

    return (
        <>
            <div className="page-heading">
                <div>
                    <h1>P Index</h1>
                    <p>
                        The Wilson Index is the longest string of consecutive events numbers, starting at 1
                    </p>
                </div>
            </div>

            {/* Summary Cards */}
            <div className="wilson-summary">

                <div className="wilson-card primary">
                    <div className="wilson-card-icon">
                        <Award size={24} />
                    </div>
                    <div className="wilson-card-label">
                        Wilson Index
                    </div>
                    <div className="wilson-card-value">
                        {data.wilson_index.toLocaleString()}
                    </div>
                    <div className="wilson-card-description">
                        Current Wilson Index score
                    </div>
                </div>

                <div className="wilson-card">
                    <div className="wilson-card-icon">
                        <CalendarCheck size={24} />
                    </div>
                    <div className="wilson-card-label">
                        Run Numbers
                    </div>
                    <div className="wilson-card-value">
                        {breakdown.length}
                    </div>
                    <div className="wilson-card-description">
                        Run numbers in this breakdown
                    </div>
                </div>

                <div className="wilson-card">
                    <div className="wilson-card-icon">
                        <MapPin size={24} />
                    </div>
                    <div className="wilson-card-label">
                        Unique Events
                    </div>
                    <div className="wilson-card-value">
                        {totalUniqueEvents}
                    </div>
                    <div className="wilson-card-description">
                        Events across all run numbers
                    </div>
                </div>

                <div className="wilson-card">
                    <div className="wilson-card-icon">
                        <TrendingUp size={24} />
                    </div>
                    <div className="wilson-card-label">
                        Total Contributions
                    </div>
                    <div className="wilson-card-value">
                        {totalContributions}
                    </div>
                    <div className="wilson-card-description">
                        Event and run-number combinations
                    </div>
                </div>

            </div>

            {/* Run Number Breakdown */}
            {/* <section className="wilson-section">
            <div className="section-heading">
            <div>
                <h2>Run Number Breakdown</h2>
                <p>
                Number of events where you've completed
                each consecutive run number.
                </p>
            </div>
            </div>

            <div className="wilson-breakdown-grid">
            {breakdown.map(run => {
                const maxEvents = Math.max(
                ...breakdown.map(item => item.number_of_events)
                );

                return (
                <div className="wilson-breakdown-card" key={run.run_number}>
                    <div className="breakdown-number">
                    <span>Run #{run.run_number}</span>
                    <strong>{run.number_of_events}</strong>
                    </div>

                    <div className="progress-track">
                    <div
                        className="progress-fill"
                        style={{
                        width: `${(run.number_of_events / maxEvents) * 100}%`
                        }}
                    />
                    </div>

                    <div className="breakdown-description">
                    Contributing events
                    </div>
                </div>
                );
            })}
            </div>
        </section> */}

            {/* Event Search */}
            <div className="wilson-search">
                <Search size={18} />
                <input
                    type="text"
                    placeholder="Search contributing events..."
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                />
            </div>

            {/* Expand / Collapse Controls */}
            <div className="wilson-controls">
                <span>
                    {filteredBreakdown.reduce(
                        (total, run) => total + run.contributing_events.length,
                        0
                    )} matching contributions
                </span>

                <div>
                    <button onClick={expandAll}>Expand all</button>
                    <button onClick={collapseAll}>Collapse all</button>
                </div>
            </div>

            {/* Contributing Events */}
            <section className="wilson-section">
                <div className="section-heading">
                    <div>
                        <h2>Contributing Events</h2>
                        <p>
                            Expand a run number to see the events
                            contributing to your Wilson Index.
                        </p>
                    </div>
                </div>

                <div className="wilson-run-list">
                    {filteredBreakdown.map(run => {
                        const isExpanded = expandedRuns.includes(run.run_number);

                        return (
                            <div className="wilson-run-card" key={run.run_number}>

                                <button
                                    className="wilson-run-header"
                                    onClick={() => toggleRun(run.run_number)}
                                    aria-expanded={isExpanded}
                                >
                                    <div className="wilson-run-title">
                                        <div className="run-icon">
                                            <Target size={19} />
                                        </div>

                                        <div>
                                            <strong>Run #{run.run_number}</strong>
                                            <span>
                                                {run.contributing_events.length} contributing events
                                                {search && ` (of ${run.number_of_events})`}
                                            </span>
                                        </div>
                                    </div>

                                    <div className="wilson-run-action">
                                        <span>{run.contributing_events.length}</span>
                                        {isExpanded
                                            ? <ChevronUp size={20} />
                                            : <ChevronDown size={20} />
                                        }
                                    </div>
                                </button>

                                {isExpanded && (
                                    <div className="wilson-event-list">
                                        {run.contributing_events.length > 0 ? (
                                            run.contributing_events.map((event, index) => (
                                                <div className="wilson-event" key={event}>
                                                    <span className="event-number">
                                                        {index + 1}
                                                    </span>
                                                    <MapPin size={15} />
                                                    <span>{event}</span>
                                                </div>
                                            ))
                                        ) : (
                                            <div className="empty-state">
                                                No matching events found.
                                            </div>
                                        )}
                                    </div>
                                )}

                            </div>
                        );
                    })}


                    {/* Event Explorer */}
                    <section className="wilson-section event-explorer">

                        <div className="section-heading">
                            <div>
                                <h2>Event Explorer</h2>
                                <p>
                                    Explore which run numbers contribute to your
                                    Wilson Index at each parkrun event.
                                </p>
                            </div>
                        </div>

                        {/* Event Search */}
                        <div className="event-explorer-search">
                            <Search size={18} />

                            <input
                                type="text"
                                placeholder="Search for a parkrun event..."
                                value={eventSearch}
                                onChange={e => {
                                    setEventSearch(e.target.value);
                                    setSelectedEvent('');
                                }}
                            />
                        </div>

                        {/* Event Selection */}
                        <div className="event-selector">
                            {filteredEvents.length > 0 ? (
                                <select
                                    value={selectedEvent}
                                    onChange={e => setSelectedEvent(e.target.value)}
                                >
                                    <option value="">Select an event...</option>

                                    {filteredEvents.map(event => (
                                        <option key={event} value={event}>
                                            {event}
                                        </option>
                                    ))}
                                </select>
                            ) : (
                                <p className="empty-state">
                                    No matching events found.
                                </p>
                            )}
                        </div>

                        {/* Selected Event Results */}
                        {selectedEvent && (
                            <div className="selected-event-results">

                                <div className="selected-event-header">
                                    <div className="selected-event-icon">
                                        <MapPin size={24} />
                                    </div>

                                    <div>
                                        <h3>{selectedEvent}</h3>
                                        <p>Wilson Index event breakdown</p>
                                    </div>
                                </div>

                                <div className="selected-event-summary">
                                    <div>
                                        <strong>{selectedEventCount}</strong>
                                        <span>Contributing run numbers</span>
                                    </div>

                                    <div>
                                        <strong>{breakdown.length - selectedEventCount}</strong>
                                        <span>Non-contributing run numbers</span>
                                    </div>
                                </div>

                                <div className="event-run-results">
                                    {breakdown.map(run => {
                                        const contributes = run.contributing_events.includes(
                                            selectedEvent
                                        );

                                        return (
                                            <div
                                                className="event-run-result"
                                                key={run.run_number}
                                            >
                                                <div className="event-run-info">
                                                    <div className="event-run-icon">
                                                        <Target size={18} />
                                                    </div>

                                                    <div>
                                                        <strong>Run #{run.run_number}</strong>
                                                        <span>
                                                            {run.number_of_events} events contribute
                                                        </span>
                                                    </div>
                                                </div>

                                                <span
                                                    className={
                                                        contributes
                                                            ? 'event-status contributing'
                                                            : 'event-status not-contributing'
                                                    }
                                                >
                                                    {contributes ? 'Contributes' : 'Not contributing'}
                                                </span>
                                            </div>
                                        );
                                    })}
                                </div>

                            </div>
                        )}

                        {!selectedEvent && (
                            <div className="event-explorer-placeholder">
                                <MapPin size={30} />
                                <p>Select a parkrun event to explore its Wilson Index contributions.</p>
                            </div>
                        )}

                    </section>

                </div>
            </section>
        </>
    );
}