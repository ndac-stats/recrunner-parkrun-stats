import { useMemo, useState } from 'react';
import { Award, CalendarDays } from 'lucide-react';

import type { Milestone } from '../types';
import { formatDate } from '../lib/utils';
import { Empty } from '../components/Status';

import milestoneData from '../data/statistics/milestones.json';


export default function Milestones() {
  const getMonthKey = (date: string) => {
    const [day, month, year] = date.split('/');
    return `${year}-${month}`;
  };

  const availableMonths = useMemo(
    () => [...new Set(milestoneData.map(m => getMonthKey(m.run_date)))]
      .sort()
      .reverse(),
    [milestoneData]
  );

  const [month, setMonth] = useState(
    availableMonths[0] || new Date().toISOString().slice(0, 7)
  );

  const shown = useMemo(() => {
    return milestoneData
      .filter(m => getMonthKey(m.run_date) === month)
      .sort((a, b) => {
        const [dayA, monthA, yearA] = a.run_date.split('/').map(Number);
        const [dayB, monthB, yearB] = b.run_date.split('/').map(Number);

        const dateA = new Date(yearA, monthA - 1, dayA);
        const dateB = new Date(yearB, monthB - 1, dayB);

        return (dateB.getTime() - dateA.getTime()) ||
          a.display_name.localeCompare(b.display_name);
      });
  }, [milestoneData, month]);
  

  const grouped = shown.reduce<Record<string, Milestone[]>>(
    (acc, m) => {
      (acc[m.run_date] ||= []).push(
        {
          id: m.parkrun_id,
          athlete: m.display_name,
          athleteId: m.parkrun_id,
          value: m.run_count
        }
      );
      return acc;
    },
    {}
  );

  return (
    <>
      <div className="page-heading">
        <div>
          <p className="eyebrow">CELEBRATE THE ACHIEVEMENTS</p>
          <h1>Milestone moments</h1>
          <p>
            Find the athletes who reached a milestone in a particular month.
          </p>
        </div>

        <div className="heading-icon">
          <Award size={34} />
        </div>
      </div>

      <section className="filter-panel milestone-filters">
        <label className="field">
          <span>Choose year and month</span>
          <input
            type="month"
            value={month}
            onChange={e => setMonth(e.target.value)}
          />
        </label>

        <div className="result-count">
          <strong>{shown.length}</strong>
          <span>
            achievement{shown.length === 1 ? '' : 's'}
          </span>
        </div>
      </section>

      {shown.length === 0 ? (
        <Empty>
          No milestones found for this month.
        </Empty>
      ) : (
        <div className="timeline">
          {Object.entries(grouped).map(([date, items]) => (
            <section className="timeline-day" key={date}>
              <div className="timeline-date">
                <CalendarDays size={17} />
                <strong>{formatDate(date.replaceAll('/', '-'))}</strong>
              </div>

              <div className="milestone-list">
                {items.map(m => (
                  <article className="milestone-row" key={m.id}>
                    <div className="medal">
                      <Award size={20} />
                    </div>

                    <div className="milestone-person">
                      <strong>{m.athlete}</strong>
                      <span>{m.athleteId || 'parkrun'}</span>
                    </div>

                    <div className="milestone-title">
                      {m.value.toLocaleString()} milestone
                    </div>
                  </article>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}
    </>
  );
}
