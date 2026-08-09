'use client';

import { useState, useEffect } from 'react';
import AuthGuard from '../../components/AuthGuard';
import { api } from '../../utils/api';

function TrackContent() {
  const [cycles, setCycles] = useState([]);
  const [symptoms, setSymptoms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Logging Form State
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0]);
  const [endDate, setEndDate] = useState('');
  const [flow, setFlow] = useState('medium');
  const [symptomTypes, setSymptomTypes] = useState([]);
  const [selectedSymptomType, setSelectedSymptomType] = useState('');
  const [severity, setSeverity] = useState(2);
  const [symptomNotes, setSymptomNotes] = useState('');

  // Active sub-tab: 'cycles' | 'symptoms'
  const [activeTab, setActiveTab] = useState('cycles');

  useEffect(() => {
    async function loadData() {
      try {
        const cLogs = await api.getCycles();
        setCycles(cLogs);
        const sLogs = await api.getSymptoms();
        setSymptoms(sLogs);
        const sTypes = await api.getSymptomTypes();
        setSymptomTypes(sTypes);
        if (sTypes.length > 0) {
          setSelectedSymptomType(sTypes[0].id.toString());
        }
      } catch (err) {
        setError(err.message || 'Error loading tracking data');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const handlePeriodLogSubmit = async (e) => {
    e.preventDefault();
    try {
      const newCycle = await api.createCycle({
        start_date: startDate,
        end_date: endDate || null,
        flow_intensity: flow
      });
      setCycles([newCycle, ...cycles]);
      setEndDate('');
    } catch (err) {
      alert(err.message || 'Error saving cycle');
    }
  };

  const handleSymptomSubmit = async (e) => {
    e.preventDefault();
    try {
      const newSymptom = await api.createSymptom({
        symptom_type_id: parseInt(selectedSymptomType),
        log_date: new Date().toISOString().split('T')[0],
        severity: parseInt(severity),
        notes: symptomNotes
      });
      setSymptoms([newSymptom, ...symptoms]);
      setSymptomNotes('');
    } catch (err) {
      alert(err.message || 'Error saving symptom');
    }
  };

  const handleDeleteCycle = async (id) => {
    if (!confirm('Are you sure you want to delete this period log?')) return;
    try {
      await api.deleteCycle(id);
      setCycles(cycles.filter(c => c.id !== id));
    } catch (err) {
      alert(err.message || 'Error deleting cycle log');
    }
  };

  const handleDeleteSymptom = async (id) => {
    if (!confirm('Are you sure you want to delete this symptom log?')) return;
    try {
      await api.deleteSymptom(id);
      setSymptoms(symptoms.filter(s => s.id !== id));
    } catch (err) {
      alert(err.message || 'Error deleting symptom log');
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: '4px' }}>Tracking Logs</h1>
      <p style={{ color: 'var(--color-ink-muted)', marginBottom: '24px', fontSize: '14px' }}>Log periods and symptoms to trace cycle fluctuations.</p>

      {/* Tab switcher */}
      <div style={{ display: 'flex', borderBottom: '1px solid var(--color-line)', marginBottom: '20px' }}>
        <button
          onClick={() => setActiveTab('cycles')}
          style={{
            flex: 1,
            padding: '12px',
            border: 'none',
            background: 'none',
            fontSize: '16px',
            fontWeight: activeTab === 'cycles' ? '600' : '400',
            color: activeTab === 'cycles' ? 'var(--color-accent-action)' : 'var(--color-ink-muted)',
            borderBottom: activeTab === 'cycles' ? '2px solid var(--color-accent-action)' : 'none',
            cursor: 'pointer'
          }}
        >
          Menstrual Cycles
        </button>
        <button
          onClick={() => setActiveTab('symptoms')}
          style={{
            flex: 1,
            padding: '12px',
            border: 'none',
            background: 'none',
            fontSize: '16px',
            fontWeight: activeTab === 'symptoms' ? '600' : '400',
            color: activeTab === 'symptoms' ? 'var(--color-accent-action)' : 'var(--color-ink-muted)',
            borderBottom: activeTab === 'symptoms' ? '2px solid var(--color-accent-action)' : 'none',
            cursor: 'pointer'
          }}
        >
          Daily Symptoms
        </button>
      </div>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '40px' }}>
          <div className="rotating-arc" style={{ width: '40px', height: '40px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
        </div>
      ) : (
        <div>
          {activeTab === 'cycles' ? (
            <div>
              {/* Period Log Form */}
              <div className="card" style={{ marginBottom: '24px' }}>
                <h3 style={{ marginBottom: '16px' }}>Add Period Entry</h3>
                <form onSubmit={handlePeriodLogSubmit}>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                    <div className="input-group">
                      <label className="input-label">Start Date</label>
                      <input type="date" className="text-input" value={startDate} onChange={(e) => setStartDate(e.target.value)} required />
                    </div>
                    <div className="input-group">
                      <label className="input-label">End Date (optional)</label>
                      <input type="date" className="text-input" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
                    </div>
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
                  <button type="submit" className="btn" style={{ padding: '10px' }}>Log Cycle Period</button>
                </form>
              </div>

              {/* Period Log List */}
              <h3>Logging History</h3>
              {cycles.length === 0 ? (
                <p style={{ color: 'var(--color-ink-muted)', marginTop: '8px' }}>No period logs tracked yet.</p>
              ) : (
                <div style={{ marginTop: '12px' }}>
                  {cycles.map((c) => (
                    <div key={c.id} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px', marginBottom: '10px' }}>
                      <div>
                        <p style={{ fontWeight: '500' }}>
                          {new Date(c.start_date).toLocaleDateString(undefined, {month: 'short', day: 'numeric', year: 'numeric'})}
                          {c.end_date ? ` to ${new Date(c.end_date).toLocaleDateString(undefined, {month: 'short', day: 'numeric', year: 'numeric'})}` : ' (ongoing)'}
                        </p>
                        <span className="phase-badge phase-menstrual" style={{ marginTop: '6px' }}>
                          {c.flow_intensity || 'medium'}
                        </span>
                      </div>
                      <button
                        onClick={() => handleDeleteCycle(c.id)}
                        style={{
                          background: 'none',
                          border: 'none',
                          color: 'var(--color-phase-menstrual)',
                          cursor: 'pointer',
                          fontSize: '13px',
                          fontWeight: '600'
                        }}
                      >
                        Delete
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div>
              {/* Symptom Log Form */}
              <div className="card" style={{ marginBottom: '24px' }}>
                <h3 style={{ marginBottom: '16px' }}>Log Today's Symptom</h3>
                <form onSubmit={handleSymptomSubmit}>
                  <div className="input-group">
                    <label className="input-label">Symptom Type</label>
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
                    <input type="text" className="text-input" value={symptomNotes} onChange={(e) => setSymptomNotes(e.target.value)} placeholder="e.g. morning cramps" />
                  </div>
                  <button type="submit" className="btn" style={{ padding: '10px' }}>Log Symptom</button>
                </form>
              </div>

              {/* Symptom List */}
              <h3>Logging History</h3>
              {symptoms.length === 0 ? (
                <p style={{ color: 'var(--color-ink-muted)', marginTop: '8px' }}>No symptoms logged yet.</p>
              ) : (
                <div style={{ marginTop: '12px' }}>
                  {symptoms.map((s) => (
                    <div key={s.id} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px', marginBottom: '10px' }}>
                      <div>
                        <p style={{ fontWeight: '500' }}>{s.symptom_label || 'Symptom'}</p>
                        <p style={{ fontSize: '12px', color: 'var(--color-ink-muted)' }}>
                          {new Date(s.log_date).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})} &middot; Phase: {s.cycle_phase || 'N/A'} (Day {s.cycle_day || '?'})
                        </p>
                        {s.notes && <p style={{ fontSize: '13px', italic: 'true', color: 'var(--color-ink-muted)', marginTop: '4px' }}>"{s.notes}"</p>}
                        <span
                          className="phase-badge"
                          style={{
                            marginTop: '6px',
                            backgroundColor: s.severity === 1 ? 'rgba(92,138,110,0.1)' : s.severity === 2 ? 'rgba(179,137,58,0.1)' : 'rgba(176,82,74,0.1)',
                            color: s.severity === 1 ? 'var(--color-risk-low)' : s.severity === 2 ? 'var(--color-risk-moderate)' : 'var(--color-risk-elevated)'
                          }}
                        >
                          {s.severity === 1 ? 'Mild' : s.severity === 2 ? 'Moderate' : 'Severe'}
                        </span>
                      </div>
                      <button
                        onClick={() => handleDeleteSymptom(s.id)}
                        style={{
                          background: 'none',
                          border: 'none',
                          color: 'var(--color-phase-menstrual)',
                          cursor: 'pointer',
                          fontSize: '13px',
                          fontWeight: '600'
                        }}
                      >
                        Delete
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function Track() {
  return (
    <AuthGuard>
      <TrackContent />
    </AuthGuard>
  );
}
