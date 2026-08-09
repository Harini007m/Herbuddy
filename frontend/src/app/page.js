'use client';

import { useState, useEffect } from 'react';
import AuthGuard from '../components/AuthGuard';
import PhaseArc from '../components/PhaseArc';
import { api } from '../utils/api';
import Link from 'next/link';

function DashboardContent() {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showLogPeriodModal, setShowLogPeriodModal] = useState(false);
  const [showLogSymptomModal, setShowLogSymptomModal] = useState(false);
  const [symptomTypes, setSymptomTypes] = useState([]);
  
  // Log Forms
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0]);
  const [endDate, setEndDate] = useState('');
  const [flow, setFlow] = useState('medium');
  const [selectedSymptomType, setSelectedSymptomType] = useState('');
  const [severity, setSeverity] = useState(2);
  const [symptomNotes, setSymptomNotes] = useState('');

  useEffect(() => {
    async function loadData() {
      try {
        const pred = await api.getPrediction();
        setPrediction(pred);
        const types = await api.getSymptomTypes();
        setSymptomTypes(types);
        if (types.length > 0) {
          setSelectedSymptomType(types[0].id.toString());
        }
      } catch (err) {
        console.error(err);
        setError('Failed to sync. Make sure your local backend server is running.');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handlePeriodLog = async (e) => {
    e.preventDefault();
    try {
      await api.createCycle({
        start_date: startDate,
        end_date: endDate || null,
        flow_intensity: flow
      });
      setShowLogPeriodModal(false);
      // Reload predictions
      const pred = await api.getPrediction();
      setPrediction(pred);
    } catch (err) {
      alert(err.message || 'Error saving cycle log');
    }
  };

  const handleSymptomLog = async (e) => {
    e.preventDefault();
    try {
      await api.createSymptom({
        symptom_type_id: parseInt(selectedSymptomType),
        log_date: new Date().toISOString().split('T')[0],
        severity: parseInt(severity),
        notes: symptomNotes
      });
      setShowLogSymptomModal(false);
      setSymptomNotes('');
      // Reload predictions to update computed phases if changed
      const pred = await api.getPrediction();
      setPrediction(pred);
    } catch (err) {
      alert(err.message || 'Error saving symptom log');
    }
  };

  // Dynamic wellness tips based on cycle phase
  const getWellnessTip = (phase) => {
    const tips = {
      menstrual: {
        title: "Nourish & Restore",
        desc: "Opt for warm, iron-rich foods like lentils, spinach, or slow-cooked stews. Gentle stretching can help soothe pelvic cramps."
      },
      follicular: {
        title: "Maximize Energy",
        desc: "Estrogen levels are rising, boosting your stamina. Great time to engage in creative problem-solving or higher-intensity workouts."
      },
      ovulatory: {
        title: "High Vitality",
        desc: "You are at your peak fertile window. Enjoy social outings, group collaboration, and support your hydration with mineral-rich foods."
      },
      luteal: {
        title: "Calm & Grounding",
        desc: "Progesterone dominates now. Focus on comforting routines, magnesium-rich snacks (dark chocolate, pumpkin seeds), and wrap up complex tasks."
      },
      default: {
        title: "Daily Awareness",
        desc: "Log your daily physical symptoms and mood to help HERBUDDY predict your wellness patterns and health risk bands."
      }
    };
    return tips[phase] || tips.default;
  };

  const currentTip = prediction && prediction.current_phase ? getWellnessTip(prediction.current_phase) : getWellnessTip('default');

  return (
    <div style={{ paddingBottom: '30px' }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
        <div>
          <h1 style={{ fontSize: '28px', color: 'var(--color-accent-action)' }}>HERBUDDY</h1>
          <p style={{ fontSize: '14px', color: 'var(--color-ink-muted)' }}>Empowering Reproductive Wellness</p>
        </div>
        {/* Status Indicator */}
        {error && <span style={{ fontSize: '11px', color: 'var(--color-phase-menstrual)', border: '1px solid var(--color-phase-menstrual)', padding: '4px 8px', borderRadius: '12px' }}>Offline</span>}
      </div>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '40px' }}>
          <div className="rotating-arc" style={{ width: '40px', height: '40px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
        </div>
      ) : (
        <>
          {/* Signature Phase Arc Widget */}
          <div className="card" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '24px' }}>
            {prediction && prediction.has_prediction ? (
              <>
                <PhaseArc
                  day={prediction.current_day || 1}
                  phase={prediction.current_phase || 'menstrual'}
                  cycleLength={prediction.average_cycle_length || 28}
                />
                <div style={{ textAlign: 'center', marginTop: '16px' }}>
                  <p style={{ fontSize: '15px', fontWeight: '500', color: 'var(--color-ink-muted)' }}>
                    Next period expected in <span className="mono-num" style={{ fontSize: '20px', fontWeight: '600', color: 'var(--color-accent-action)' }}>{prediction.countdown}</span> days
                  </p>
                  {prediction.predicted_next_start && (
                    <p style={{ fontSize: '12px', color: 'var(--color-ink-muted)', marginTop: '4px' }}>
                      Prediction: {new Date(prediction.predicted_next_start).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})}
                    </p>
                  )}
                </div>
              </>
            ) : (
              <div style={{ textAlign: 'center', padding: '20px' }}>
                <p style={{ color: 'var(--color-ink-muted)', marginBottom: '16px' }}>No cycle logs tracked yet. Start tracking to initialize your prediction engine.</p>
                <button className="btn" onClick={() => setShowLogPeriodModal(true)}>Log Your Period Start</button>
              </div>
            )}
          </div>

          {/* Quick-Log Actions */}
          {prediction && prediction.has_prediction && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '16px' }}>
              <button className="btn" onClick={() => setShowLogPeriodModal(true)} style={{ padding: '12px' }}>
                + Period Log
              </button>
              <button className="btn btn-secondary" onClick={() => setShowLogSymptomModal(true)} style={{ padding: '12px' }}>
                + Symptom Log
              </button>
            </div>
          )}

          {/* Wellness Suggestions */}
          <div className="card">
            <span className="phase-badge phase-follicular" style={{ marginBottom: '8px' }}>Phase Insight</span>
            <h3 style={{ marginTop: '4px', fontSize: '18px' }}>{currentTip.title}</h3>
            <p style={{ fontSize: '14px', color: 'var(--color-ink-muted)', lineHeight: '1.4' }}>{currentTip.desc}</p>
          </div>

          {/* Risk Assessment Banner */}
          <div className="card" style={{ borderLeft: '4px solid var(--color-accent-action)', backgroundColor: 'rgba(91, 74, 138, 0.02)' }}>
            <h3>Reproductive Risk Screening</h3>
            <p style={{ fontSize: '13px', color: 'var(--color-ink-muted)', marginBottom: '12px' }}>
              Get an analytical screen for indicators relating to PCOS, Anemia, and hormonal variability.
            </p>
            <Link href="/insights" style={{ fontSize: '14px', fontWeight: '600', color: 'var(--color-accent-action)', textDecoration: 'none' }}>
              Check Risk Bands &rarr;
            </Link>
          </div>
        </>
      )}

      {/* LOG PERIOD MODAL */}
      {showLogPeriodModal && (
        <div style={{ position: 'fixed', top: 0, left: 50, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.4)', zIndex: 2000, display: 'flex', justifyContent: 'center', alignItems: 'center', left: '50%', transform: 'translateX(-50%)', maxWidth: '480px', width: '100%' }}>
          <div className="card" style={{ width: '90%', margin: 0 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
              <h2>Log Cycle Period</h2>
              <button onClick={() => setShowLogPeriodModal(false)} style={{ background: 'none', border: 'none', fontSize: '20px', cursor: 'pointer' }}>&times;</button>
            </div>
            <form onSubmit={handlePeriodLog}>
              <div className="input-group">
                <label className="input-label">Period Start Date</label>
                <input type="date" className="text-input" value={startDate} onChange={(e) => setStartDate(e.target.value)} required />
              </div>
              <div className="input-group">
                <label className="input-label">Period End Date (optional)</label>
                <input type="date" className="text-input" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
              </div>
              <div className="input-group">
                <label className="input-label">Flow Intensity</label>
                <select className="select-input" value={flow} onChange={(e) => setFlow(e.target.value)}>
                  <option value="spotting">Spotting</option>
                  <option value="light">Light</option>
                  <option value="medium">Medium</option>
                  <option value="heavy">Heavy</option>
                </select>
              </div>
              <button type="submit" className="btn">Save Period Log</button>
            </form>
          </div>
        </div>
      )}

      {/* LOG SYMPTOM MODAL */}
      {showLogSymptomModal && (
        <div style={{ position: 'fixed', top: 0, left: 50, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.4)', zIndex: 2000, display: 'flex', justifyContent: 'center', alignItems: 'center', left: '50%', transform: 'translateX(-50%)', maxWidth: '480px', width: '100%' }}>
          <div className="card" style={{ width: '90%', margin: 0 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
              <h2>Log Symptoms</h2>
              <button onClick={() => setShowLogSymptomModal(false)} style={{ background: 'none', border: 'none', fontSize: '20px', cursor: 'pointer' }}>&times;</button>
            </div>
            <form onSubmit={handleSymptomLog}>
              <div className="input-group">
                <label className="input-label">Select Symptom</label>
                <select className="select-input" value={selectedSymptomType} onChange={(e) => setSelectedSymptomType(e.target.value)}>
                  {symptomTypes.map((type) => (
                    <option key={type.id} value={type.id}>{type.label} ({type.category})</option>
                  ))}
                </select>
              </div>
              <div className="input-group">
                <label className="input-label">Severity: {severity === 1 ? 'Mild' : severity === 2 ? 'Moderate' : 'Severe'}</label>
                <input type="range" min="1" max="3" value={severity} onChange={(e) => setSeverity(parseInt(e.target.value))} style={{ width: '100%', accentColor: 'var(--color-accent-action)' }} />
              </div>
              <div className="input-group">
                <label className="input-label">Notes (optional)</label>
                <textarea className="text-input" value={symptomNotes} onChange={(e) => setSymptomNotes(e.target.value)} rows="3" placeholder="e.g. occurred in the morning" />
              </div>
              <button type="submit" className="btn">Save Symptom Log</button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default function Home() {
  return (
    <AuthGuard>
      <DashboardContent />
    </AuthGuard>
  );
}
