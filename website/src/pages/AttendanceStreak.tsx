import { useState } from "react";

import streakStats from '../data/statistics/attendance_streak.json';

type Streak = {
    display_name: string;
    longest_streak: number;
    longest_streak_start: string;
    longest_streak_end: string;
    current_streak: number;
    current_streak_start: string;
};

type Tab = "all_time" | "current";

const allTime = streakStats.all_time as Streak[];
const current = streakStats.current as Streak[];

function formatDate(date: string) {
    return date;
}

function getInitials(name: string) {
    return name
        .split(" ")
        .map((part) => part[0])
        .slice(0, 2)
        .join("")
        .toUpperCase();
}

function StreakRow({
    person,
    index,
    tab,
    maxStreak,
}: {
    person: Streak;
    index: number;
    tab: Tab;
    maxStreak: number;
}) {
    const streak =
        tab === "all_time"
            ? person.longest_streak
            : person.current_streak;

    const start =
        tab === "all_time"
            ? person.longest_streak_start
            : person.current_streak_start;

    const end =
        tab === "all_time"
            ? person.longest_streak_end
            : null;

    const percentage = (streak / maxStreak) * 100;

    return (
        <div className="streak-row">
            <div className="streak-rank">
                {index < 3 ? (
                    <span className={`rank-medal rank-${index + 1}`}>
                        {index + 1}
                    </span>
                ) : (
                    <span className="rank-number">{index + 1}</span>
                )}
            </div>

            <div className="streak-person">
                <div className={`person-avatar avatar-${index % 5}`}>
                    {getInitials(person.display_name)}
                </div>
                <div className="person-info">
                    <strong>{person.display_name}</strong>
                    <span>
                        {formatDate(start)}
                        {end ? ` – ${formatDate(end)}` : " – Present"}
                    </span>
                </div>
            </div>

            <div className="streak-progress">
                <div className="streak-progress-track">
                    <div
                        className={`streak-progress-fill ${tab === "current" ? "current-fill" : ""
                            }`}
                        style={{ width: `${percentage}%` }}
                    />
                </div>
            </div>

            <div className="streak-count">
                <strong>{streak}</strong>
                <span>weeks</span>
            </div>
        </div>
    );
}

export default function AttendanceStreak() {
    const [activeTab, setActiveTab] = useState<Tab>("all_time");

    const people = activeTab === "all_time" ? allTime : current;

    const maxStreak = Math.max(
        ...people.map((person) =>
            activeTab === "all_time"
                ? person.longest_streak
                : person.current_streak
        )
    );

    const recordHolder = allTime[0];
    const currentLeader = current.reduce((leader, person) =>
        person.current_streak > leader.current_streak
            ? person
            : leader
    );
    return (
        <>
            <div className="page-heading">
                <div>
                    <h1>Attendance Streak</h1>
                    <p>
                        Consecutive attendance at parkrun. Special event days don't count towards (or break) the streak.
                    </p>
                </div>
            </div>

            <section className="streak-highlight-grid">
                <div className="streak-highlight">
                    <div className="highlight-icon">🏆</div>
                    <div className="eyebrow">ALL-TIME LEADER</div>
                    <h3>{recordHolder.display_name}</h3>
                    <div className="highlight-number">
                        {recordHolder.longest_streak}
                        <span> weeks</span>
                    </div>
                    <p>
                        {recordHolder.longest_streak_start}
                        {" – "}
                        {recordHolder.longest_streak_end}
                    </p>
                </div>

                <div className="streak-highlight active-highlight">
                    <div className="highlight-icon">🔥</div>
                    <div className="eyebrow">CURRENT STREAK LEADER</div>
                    <h3>{currentLeader.display_name}</h3>
                    <div className="highlight-number">
                        {currentLeader.current_streak}
                        <span> weeks</span>
                    </div>
                    <p>
                        Since {currentLeader.current_streak_start}
                    </p>
                </div>
            </section>

            <section className="section-heading streak-section-heading">
                <div>
                    <div className="eyebrow">THE LEADERBOARD</div>
                    <h2>Consistency champions</h2>
                    <p>
                        The people with the longest attendance streaks.
                    </p>
                </div>
            </section>

            <section className="streak-leaderboard">
                <div className="streak-tabs">
                    <button
                        className={`streak-tab ${activeTab === "all_time" ? "active" : ""
                            }`}
                        onClick={() => setActiveTab("all_time")}
                    >
                        <span>🏆</span>
                        All-time
                    </button>

                    <button
                        className={`streak-tab ${activeTab === "current" ? "active" : ""
                            }`}
                        onClick={() => setActiveTab("current")}
                    >
                        <span>🔥</span>
                        Current streaks
                    </button>
                </div>

                <div className="leaderboard-header">
                    <span>RANK</span>
                    <span>PARTICIPANT</span>
                    <span>PROGRESS</span>
                    <span>STREAK</span>
                </div>

                <div className="streak-list">
                    {people.map((person, index) => (
                        <StreakRow
                            key={person.display_name}
                            person={person}
                            index={index}
                            tab={activeTab}
                            maxStreak={maxStreak}
                        />
                    ))}
                </div>

                <div className="leaderboard-footer">
                    Showing {people.length} participants
                    <span>
                        {activeTab === "all_time"
                            ? "Longest recorded streaks"
                            : "Currently active streaks"}
                    </span>
                </div>
            </section>


        </>
    );
}