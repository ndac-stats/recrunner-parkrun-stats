
import { useMemo, useState } from "react";
import yellowTops from '../data/yellow-tops.json';

type YellowTopsData = Record<string, string[]>;

const data = yellowTops as YellowTopsData;

export default function YellowTops() {
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState<"name" | "count">("name");

  const locations = Object.entries(data);

  const totalAppearances = locations.reduce(
    (total, [, members]) => total + members.length,
    0
  );

  const uniqueMembers = new Set(
    locations.flatMap(([, members]) => members)
  ).size;

  const filteredLocations = useMemo(() => {
    return locations
      .filter(([location, members]) => {
        const query = search.toLowerCase();

        return (
          location.toLowerCase().includes(query) ||
          members.some(member => member.toLowerCase().includes(query))
        );
      })
      .sort(([nameA, membersA], [nameB, membersB]) => {
        if (sortBy === "count") {
          return membersB.length - membersA.length;
        }

        return nameA.localeCompare(nameB);
      });
  }, [search, sortBy]);

  return (
    <div className="app">
      <header className="hero">
        <div className="hero-content">
          <div className="shirt-icon">👕</div>
          <p className="eyebrow">CLUB CHALLENGE</p>
          <h1>Yellow Top Tracker</h1>
          <p className="subtitle">
            Tracking where our club colours have been spotted at parkrun.
          </p>
        </div>
      </header>

      <main className="container">
        <section className="stats">
          <div className="stat-card">
            <span className="stat-icon">📍</span>
            <div className="stat-number">{locations.length}</div>
            <div className="stat-label">parkrun locations</div>
          </div>

          <div className="stat-card">
            <span className="stat-icon">👕</span>
            <div className="stat-number">{totalAppearances}</div>
            <div className="stat-label">shirt appearances</div>
          </div>

          <div className="stat-card">
            <span className="stat-icon">🏃</span>
            <div className="stat-number">{uniqueMembers}</div>
            <div className="stat-label">club members</div>
          </div>
        </section>

        <section className="locations-section">
          <div className="section-heading">
            <div>
              <h2>Where have we been?</h2>
              <p>Explore all the parkruns featuring our yellow tops.</p>
            </div>
            <span className="result-count">
              {filteredLocations.length} locations
            </span>
          </div>

          <div className="toolbar">
            <input
              type="search"
              placeholder="🔍 Search locations or members..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              className="search-input"
            />

            <select
              value={sortBy}
              onChange={e =>
                setSortBy(e.target.value as "name" | "count")
              }
              className="sort-select"
            >
              <option value="name">Sort by name</option>
              <option value="count">Most appearances</option>
            </select>
          </div>

          <div className="location-grid">
            {filteredLocations.map(([location, members]) => (
              <details className="location-card" key={location}>
                <summary className="location-header">
                  <div className="location-pin">📍</div>

                  <div className="location-info">
                    <h3>{location}</h3>
                    <span>
                      {members.length}{" "}
                      {members.length === 1 ? "appearance" : "appearances"}
                    </span>
                  </div>

                  <div className="count-badge">{members.length}</div>

                  <span className="expand-icon">▼</span>
                </summary>

                <div className="member-list">
                  {members.map((member, index) => (
                    <div className="member" key={`${member}-${index}`}>
                      <span className="member-avatar">
                        {member
                          .split(" ")
                          .map(n => n[0])
                          .slice(0, 2)
                          .join("")}
                      </span>

                      <span>{member}</span>
                      <span className="shirt">👕</span>
                    </div>
                  ))}
                </div>
              </details>
            ))}
          </div>


          {filteredLocations.length === 0 && (
            <div className="empty-state">
              <span>🔎</span>
              <h3>No parkruns found</h3>
              <p>Try searching for another location or member.</p>
            </div>
          )}
        </section>

        <footer>
          <p>💛 Showing off our club colours, one parkrun at a time.</p>
        </footer>
      </main>
    </div>
  );
}