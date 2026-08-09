'use client';

import { useState, useEffect } from 'react';
import AuthGuard from '../../components/AuthGuard';
import { api } from '../../utils/api';

function TrackContent() {
  const [cycles, setCycles] = useState([]);
  const [symptoms, setSymptoms] = useState([]);
  const [labs, setLabs] = useState([]);
  const [meds, setMeds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Logging Form State (Period)
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0]);
  const [endDate, setEndDate] = useState('');
  const [flow, setFlow] = useState('medium');
  
  // Symptoms Form State
  const [symptomTypes, setSymptomTypes] = useState([]);
  const [selectedSymptomType, setSelectedSymptomType] = useState('');
  const [severity, setSeverity] = useState(2);
  const [symptomNotes, setSymptomNotes] = useState('');

  // Labs Form State
  const [testType, setTestType] = useState('ferritin');
  const [value, setValue] = useState('');
  const [unit, setUnit] = useState('ng/mL');
  const [refRange, setRefRange] = useState('');
  const [testDate, setTestDate] = useState(new Date().toISOString().split('T')[0]);

  // Medications Form State
  const [medName, setMedName] = useState('');
  const [dosage, setDosage] = useState('');
  const [frequency, setFrequency] = useState('daily');
  const [medStartDate, setMedStartDate] = useState(new Date().toISOString().split('T')[0]);
  const [medEndDate, setMedEndDate] = useState('');
  const [medNotes, setMedNotes] = useState('');

  // Active sub-tab: 'cycles' | 'symptoms' | 'labs' | 'meds'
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

        const labLogs = await api.getLabs();
        setLabs(labLogs);

        const medLogs = await api.getMedications();
        setMeds(medLogs);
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

  const handleLabSubmit = async (e) => {
    e.preventDefault();
    try {
      const newLab = await api.addLab({
        test_type: testType,
        value: parseFloat(value),
        unit: unit,
        reference_range: refRange || null,
        test_date: testDate
      });
      setLabs([newLab, ...labs]);
      setValue('');
      setRefRange('');
    } catch (err) {
      alert(err.message || 'Error saving lab result');
    }
  };

  const handleMedSubmit = async (e) => {
    e.preventDefault();
    try {
      const newMed = await api.addMedication({
        name: medName,
        dosage: dosage || null,
        frequency: frequency || null,
        start_date: medStartDate,
        end_date: medEndDate || null,
        notes: medNotes || null
      });
      setMeds([newMed, ...meds]);
      setMedName('');
      setDosage('');
      setMedNotes('');
    } catch (err) {
      alert(err.message || 'Error saving medication');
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

  const handleDeleteLab = async (id) => {
    if (!confirm('Are you sure you want to delete this lab entry?')) return;
    try {
      await api.deleteLab(id);
      setLabs(labs.filter(l => l.id !== id));
    } catch (err) {
      alert(err.message || 'Error deleting lab entry');
    }
  };

  const handleDeleteMed = async (id) => {
    if (!confirm('Are you sure you want to delete this medication log?')) return;
    try {
      await api.deleteMedication(id);
      setMeds(meds.filter(m => m.id !== id));
    } catch (err) {
      alert(err.message || 'Error deleting medication entry');
    }
  };

  const getSeverityLabel = (sev) => {
    if (sev === 1) return 'Mild';
    if (sev === 2) return 'Moderate';
    return 'Severe';
  };

  return (
    <div>
      <h1 style={{ marginBottom: '4px' }}>Tracking Logs</h1>
      <p style={{ color: 'var(--color-ink-muted)', marginBottom: '24px', fontSize: '14px' }}>
        Log clinical parameters to build historical risk correlation models.
      </p>

      {/* Tab switcher */}
      <div style={{ display: 'flex', borderBottom: '1px solid var(--color-line)', marginBottom: '20px', overflowX: 'auto' }}>
        {['cycles', 'symptoms', 'labs', 'meds'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            style={{
              flex: 1,
              padding: '12px 6px',
              border: 'none',
              background: 'none',
              fontSize: '14px',
              fontWeight: activeTab === tab ? '600' : '400',
              color: activeTab === tab ? 'var(--color-accent-action)' : 'var(--color-ink-muted)',
              borderBottom: activeTab === tab ? '2px solid var(--color-accent-action)' : 'none',
              cursor: 'pointer',
              whiteSpace: 'nowrap'
            }}
          >
            {tab === 'cycles' ? 'Cycles' : tab === 'symptoms' ? 'Symptoms' : tab === 'labs' ? 'Lab Values' : 'Medications'}
          </button>
        ))}
      </div>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '40px' }}>
          <div className="rotating-arc" style={{ width: '40px', height: '40px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
        </div>
      ) : (
        <div>
          {/* CYCLES TAB */}
          {activeTab === 'cycles' && (
            <div>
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
          )}

          {/* SYMPTOMS TAB */}
          {activeTab === 'symptoms' && (
            <div>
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
                        {s.notes && <p style={{ fontSize: '13px', fontStyle: 'italic', color: 'var(--color-ink-muted)', marginTop: '4px' }}>"{s.notes}"</p>}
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

          {/* LABS TAB */}
          {activeTab === 'labs' && (
            <div>
              <div className="card" style={{ marginBottom: '24px' }}>
                <h3 style={{ marginBottom: '16px' }}>Log Lab Test Value</h3>
                <form onSubmit={handleLabSubmit}>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                    <div className="input-group">
                      <label className="input-label">Test Type</label>
                      <select className="select-input" value={testType} onChange={(e) => setTestType(e.target.value)}>
                        <option value="ferritin">Ferritin (Iron)</option>
                        <option value="tsh">TSH (Thyroid)</option>
                        <option value="estrogen">Estrogen</option>
                        <option value="progesterone">Progesterone</option>
                        <option value="hemoglobin">Hemoglobin</option>
                      </select>
                    </div>
                    <div className="input-group">
                      <label className="input-label">Date of Test</label>
                      <input type="date" className="text-input" value={testDate} onChange={(e) => setTestDate(e.target.value)} required />
                    </div>
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                    <div className="input-group">
                      <label className="input-label">Measured Value</label>
                      <input type="number" step="0.001" className="text-input" value={value} onChange={(e) => setValue(e.target.value)} placeholder="0.0" required />
                    </div>
                    <div className="input-group">
                      <label className="input-label">Unit</label>
                      <input type="text" className="text-input" value={unit} onChange={(e) => setUnit(e.target.value)} required />
                    </div>
                  </div>
                  <div className="input-group">
                    <label className="input-label">Reference Range (optional)</label>
                    <input type="text" className="text-input" value={refRange} onChange={(e) => setRefRange(e.target.value)} placeholder="e.g. 15 - 150 ng/mL" />
                  </div>
                  <button type="submit" className="btn" style={{ padding: '10px' }}>Log Lab Value</button>
                </form>
              </div>

              <h3>Laboratory Records</h3>
              {labs.length === 0 ? (
                <p style={{ color: 'var(--color-ink-muted)', marginTop: '8px' }}>No laboratory entries logged.</p>
              ) : (
                <div style={{ marginTop: '12px' }}>
                  {labs.map((l) => (
                    <div key={l.id} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px', marginBottom: '10px' }}>
                      <div>
                        <p style={{ fontWeight: '600' }}>{l.test_type.toUpperCase()}</p>
                        <p style={{ fontSize: '13px', color: 'var(--color-ink)', marginTop: '4px' }}>
                          Value: <span style={{ fontWeight: '600' }}>{l.value} {l.unit}</span>
                        </p>
                        <p style={{ fontSize: '11px', color: 'var(--color-ink-muted)', marginTop: '2px' }}>
                          Reference range: {l.reference_range || 'N/A'} | Date: {new Date(l.test_date).toLocaleDateString()}
                        </p>
                      </div>
                      <button
                        onClick={() => handleDeleteLab(l.id)}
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

          {/* MEDICATIONS TAB */}
          {activeTab === 'meds' && (
            <div>
              <div className="card" style={{ marginBottom: '24px' }}>
                <h3 style={{ marginBottom: '16px' }}>Log Medication / Supplement</h3>
                <form onSubmit={handleMedSubmit}>
                  <div className="input-group">
                    <label className="input-label">Name</label>
                    <input type="text" className="text-input" value={medName} onChange={(e) => setMedName(e.target.value)} placeholder="e.g. Iron Supplement, Metformin" required />
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                    <div className="input-group">
                      <label className="input-label">Dosage</label>
                      <input type="text" className="text-input" value={dosage} onChange={(e) => setDosage(e.target.value)} placeholder="e.g. 50mg, 1 tablet" />
                    </div>
                    <div className="input-group">
                      <label className="input-label">Frequency</label>
                      <select className="select-input" value={frequency} onChange={(e) => setFrequency(e.target.value)}>
                        <option value="daily">Daily</option>
                        <option value="every_other_day">Every Other Day</option>
                        <option value="weekly">Weekly</option>
                        <option value="as_needed">As Needed (PRN)</option>
                      </select>
                    </div>
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                    <div className="input-group">
                      <label className="input-label">Start Date</label>
                      <input type="date" className="text-input" value={medStartDate} onChange={(e) => setMedStartDate(e.target.value)} required />
                    </div>
                    <div className="input-group">
                      <label className="input-label">End Date (optional)</label>
                      <input type="date" className="text-input" value={medEndDate} onChange={(e) => setMedEndDate(e.target.value)} />
                    </div>
                  </div>
                  <div className="input-group">
                    <label className="input-label">Notes (optional)</label>
                    <input type="text" className="text-input" value={medNotes} onChange={(e) => setMedNotes(e.target.value)} placeholder="e.g. Take with breakfast" />
                  </div>
                  <button type="submit" className="btn" style={{ padding: '10px' }}>Log Medication</button>
                </form>
              </div>

              <h3>Current Medications</h3>
              {meds.length === 0 ? (
                <p style={{ color: 'var(--color-ink-muted)', marginTop: '8px' }}>No medications logged.</p>
              ) : (
                <div style={{ marginTop: '12px' }}>
                  {meds.map((m) => (
                    <div key={m.id} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px', marginBottom: '10px' }}>
                      <div>
                        <p style={{ fontWeight: '600' }}>{m.name}</p>
                        <p style={{ fontSize: '12px', color: 'var(--color-ink-muted)', marginTop: '4px' }}>
                          Dosage: {m.dosage || 'N/A'} | Frequency: {m.frequency || 'N/A'}
                        </p>
                        <p style={{ fontSize: '11px', color: 'var(--color-ink-muted)', marginTop: '2px' }}>
                          Duration: {new Date(m.start_date).toLocaleDateString()} to {m.end_date ? new Date(m.end_date).toLocaleDateString() : 'Ongoing'}
                        </p>
                        {m.notes && <p style={{ fontSize: '12px', marginTop: '6px', fontStyle: 'italic' }}>Notes: {m.notes}</p>}
                      </div>
                      <button
                        onClick={() => handleDeleteMed(m.id)}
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
