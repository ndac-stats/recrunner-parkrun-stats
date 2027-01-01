import React from 'react';
import ReactDOM from 'react-dom/client';
import { HashRouter, Route, Routes } from 'react-router-dom';
import { useEffect, useState } from 'react';

import SiteLayout from './components/SiteLayout';
import { ErrorState, Loading } from './components/Status';

import Overview from './pages/Overview';
import Milestones from './pages/Milestones';
import Results from './pages/Results';
import PIndex from './pages/PIndex';
import WilsonIndex from './pages/WilsonIndexEvents';
import AverageLocation from './pages/AverageLocation';
import AttendanceStreak from './pages/AttendanceStreak';
import AverageFinisher from './pages/AverageFinisher';
import YellowTops from './pages/YellowTops';
import EventDistances from './pages/EventDistances';
import ParkrunVoronoiMap from './pages/Map';

import { loadResults } from './lib/results';

import type { ParkrunResult } from './types';

import './styles.css';

function App() {
  const [results, setResults] = useState<ParkrunResult[] | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    try {
      setResults(loadResults());
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  return <HashRouter>
    <Routes>
      <Route element={<SiteLayout />}>
        {error ? <Route path="*" element={<ErrorState message={error} />} /> : !results ? <Route path="*" element={<Loading />} /> : <>
          <Route path="/" element={<Overview results={results} />} />
          <Route path="/milestones" element={<Milestones />} />
          <Route path="/results" element={<Results results={results} />} />
          <Route path="/stats/p-index" element={<PIndex />} />
          <Route path="/stats/wilson-index-events" element={<WilsonIndex />} />
          <Route path="/stats/average-location" element={<AverageLocation />} />
          <Route path="/stats/attendance-streak" element={<AttendanceStreak />} />
          <Route path="/stats/average-finisher" element={<AverageFinisher />} />
          <Route path="/yellow-tops" element={<YellowTops />} />
          <Route path="/stats/event-distances" element={<EventDistances />} />
          <Route path="/map" element={<ParkrunVoronoiMap results={results} />} />
          <Route path="*" element={<h1>Page not found</h1>} />
        </>}
      </Route>
    </Routes>
  </HashRouter>;
}

ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><App /></React.StrictMode>);
