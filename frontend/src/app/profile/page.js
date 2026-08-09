'use client';

import { useState, useEffect } from 'react';
import AuthGuard from '../../components/AuthGuard';
import { api } from '../../utils/api';

function ProfileContent() {
  const [profile, setProfile] = useState(null);
  const [prefs, setPrefs] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  // Editable Profile state
  const [age, setAge] = useState('');
  const [avgCycle, setAvgCycle] = useState('');
  const [avgPeriod, setAvgPeriod] = useState('');
  const [goals, setGoals] = useState([]);
  const [conditions, setConditions] = useState([]);

  // Editable Preferences state
  const [periodRem, setPeriodRem] = useState(true);
  const [symptomRem, setSymptomRem] = useState(true);
  const [tipsRem, setTipsRem] = useState(true);
  const [freq, setFreq] = useState('daily');

  useEffect(() => {
    async function loadProfile() {
      try {
        const pData = await api.getProfile();
        setProfile(pData);
        setAge(pData.age || '');
        setAvgCycle(pData.average_cycle_length || '');
        setAvgPeriod(pData.average_period_length || '');
        setGoals(pData.health_goals || []);
        setConditions(pData.known_conditions || []);

        const prefData = await api.getPreferences();
        setPrefs(prefData);
        setPeriodRem(prefData.period_reminder);
        setSymptomRem(prefData.symptom_log_reminder);
        setTipsRem(prefData.wellness_tips);
        setFreq(prefData.reminder_frequency);
      } catch (err) {
        setError(err.message || 'Error loading profile settings');
      } finally {
        setLoading(false);
      }
    }
    loadProfile();
  }, []);

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updated = await api.updateProfile({
        age: age ? parseInt(age) : null,
        average_cycle_length: avgCycle ? parseInt(avgCycle) : null,
        average_period_length: avgPeriod ? parseInt(avgPeriod) : null,
        health_goals: goals,
        known_conditions: conditions
      });
      setProfile(updated);
      alert('Health profile updated successfully.');
    } catch (err) {
      alert(err.message || 'Error saving profile');
    } finally {
      setSaving(false);
    }
  };

  const handlePreferencesSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updated = await api.updatePreferences({
        period_reminder: periodRem,
        symptom_log_reminder: symptomRem,
        wellness_tips: tipsRem,
        reminder_frequency: freq
      });
      setPrefs(updated);
      alert('Notification preferences saved.');
    } catch (err) {
      alert(err.message || 'Error saving preferences');
    } finally {
      setSaving(false);
    }
  };

  const handleExportData = async () => {
    try {
      // Export cycles and symptoms aggregated
      const cycles = await api.getCycles();
      const symptoms = await api.getSymptoms();
      const exportBlob = new Blob([JSON.stringify({ cycles, symptoms }, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(exportBlob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Herbuddy_Health_Data_Export_${new Date().toISOString().split('T')[0]}.json`;
      a.click();
    } catch (err) {
      alert('Error exporting data: ' + err.message);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('herbuddy_token');
    localStorage.removeItem('herbuddy_user_id');
    window.location.reload();
  };

  const handleDeleteAccount = async () => {
    if (!confirm('WARNING: Are you sure you want to permanently delete your account and all associated health data? This cannot be undone.')) {
      return;
    }
    
    try {
      await api.deleteAccount();
      localStorage.removeItem('herbuddy_token');
      localStorage.removeItem('herbuddy_user_id');
      alert('Your account and all records have been permanently deleted.');
      window.location.reload();
    } catch (err) {
      alert(err.message || 'Error deleting account');
    }
  };

  const toggleGoal = (goal) => {
    if (goals.includes(goal)) {
      setGoals(goals.filter(g => g !== goal));
    } else {
      setGoals([...goals, goal]);
    }
  };

  const toggleCondition = (cond) => {
    if (conditions.includes(cond)) {
      setConditions(conditions.filter(c => c !== cond));
    } else {
      setConditions([...conditions, cond]);
    }
  };

  return (
    <div style={{ paddingBottom: '40px' }}>
      <h1 style={{ marginBottom: '4px' }}>Settings</h1>
      <p style={{ color: 'var(--color-ink-muted)', marginBottom: '24px', fontSize: '14px' }}>Configure your healthcare parameters and preferences.</p>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '40px' }}>
          <div className="rotating-arc" style={{ width: '40px', height: '40px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
        </div>
      ) : (
        <div>
          {/* Health Profile Edit */}
          <div className="card" style={{ marginBottom: '24px' }}>
            <h3 style={{ marginBottom: '16px' }}>Edit Health Profile</h3>
            <form onSubmit={handleProfileSave}>
              <div className="input-group">
                <label className="input-label">Age</label>
                <input type="number" className="text-input" value={age} onChange={(e) => setAge(e.target.value)} />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                <div className="input-group">
                  <label className="input-label">Avg Cycle Length (days)</label>
                  <input type="number" className="text-input" value={avgCycle} onChange={(e) => setAvgCycle(e.target.value)} />
                </div>
                <div className="input-group">
                  <label className="input-label">Avg Period Length (days)</label>
                  <input type="number" className="text-input" value={avgPeriod} onChange={(e) => setAvgPeriod(e.target.value)} />
                </div>
              </div>

              <div className="input-group">
                <label className="input-label">Health Goals</label>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {['track_cycle', 'understand_symptoms', 'monitor_condition', 'general_wellness'].map((goal) => {
                    const isSelected = goals.includes(goal);
                    return (
                      <button
                        key={goal}
                        type="button"
                        onClick={() => toggleGoal(goal)}
                        style={{
                          padding: '6px 12px',
                          borderRadius: '16px',
                          border: '1px solid var(--color-line)',
                          background: isSelected ? 'var(--color-accent-action)' : 'var(--color-surface)',
                          color: isSelected ? '#FFFFFF' : 'var(--color-ink)',
                          fontSize: '12px',
                          cursor: 'pointer'
                        }}
                      >
                        {goal.replace('_', ' ').toUpperCase()}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="input-group" style={{ marginBottom: '24px' }}>
                <label className="input-label">Conditions</label>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {['pcos', 'anemia', 'thyroid'].map((cond) => {
                    const isSelected = conditions.includes(cond);
                    return (
                      <button
                        key={cond}
                        type="button"
                        onClick={() => toggleCondition(cond)}
                        style={{
                          padding: '6px 12px',
                          borderRadius: '16px',
                          border: '1px solid var(--color-line)',
                          background: isSelected ? 'var(--color-accent-action)' : 'var(--color-surface)',
                          color: isSelected ? '#FFFFFF' : 'var(--color-ink)',
                          fontSize: '12px',
                          cursor: 'pointer'
                        }}
                      >
                        {cond.toUpperCase()}
                      </button>
                    );
                  })}
                </div>
              </div>

              <button type="submit" className="btn" disabled={saving}>
                Save Health Profile
              </button>
            </form>
          </div>

          {/* Notification Preferences */}
          <div className="card" style={{ marginBottom: '24px' }}>
            <h3 style={{ marginBottom: '16px' }}>Notification Reminders</h3>
            <form onSubmit={handlePreferencesSave}>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '20px' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '10px', cursor: 'pointer', fontSize: '14px' }}>
                  <input type="checkbox" checked={periodRem} onChange={(e) => setPeriodRem(e.target.checked)} style={{ accentColor: 'var(--color-accent-action)' }} />
                  Period Predictions & Ovulation Reminders
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '10px', cursor: 'pointer', fontSize: '14px' }}>
                  <input type="checkbox" checked={symptomRem} onChange={(e) => setSymptomRem(e.target.checked)} style={{ accentColor: 'var(--color-accent-action)' }} />
                  Daily Symptom Logging Prompts
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '10px', cursor: 'pointer', fontSize: '14px' }}>
                  <input type="checkbox" checked={tipsRem} onChange={(e) => setTipsRem(e.target.checked)} style={{ accentColor: 'var(--color-accent-action)' }} />
                  Daily Wellness Tips & Insights
                </label>
              </div>
              <div className="input-group">
                <label className="input-label">Frequency</label>
                <select className="select-input" value={freq} onChange={(e) => setFreq(e.target.value)}>
                  <option value="daily">Daily Prompts</option>
                  <option value="every_other_day">Every Other Day</option>
                  <option value="off">Mute All Prompts</option>
                </select>
              </div>
              <button type="submit" className="btn" disabled={saving}>
                Save Reminders
              </button>
            </form>
          </div>

          {/* Privacy controls & Deletion */}
          <div className="card" style={{ border: '1px solid var(--color-line)', padding: '24px' }}>
            <h3 style={{ marginBottom: '12px' }}>Privacy & Data Controls</h3>
            <p style={{ fontSize: '13px', color: 'var(--color-ink-muted)', marginBottom: '16px' }}>
              You have full control over your health metrics. You can export or permanently delete your history at any time.
            </p>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <button onClick={handleExportData} className="btn btn-secondary" style={{ padding: '10px' }}>
                Export Health Data (JSON)
              </button>
              <button onClick={handleLogout} className="btn btn-secondary" style={{ padding: '10px', color: 'var(--color-ink-muted)', borderColor: 'var(--color-line)' }}>
                Log Out of Session
              </button>
              <button onClick={handleDeleteAccount} className="btn" style={{ padding: '10px', backgroundColor: 'var(--color-phase-menstrual)' }}>
                Permanently Delete My Account
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function Profile() {
  return (
    <AuthGuard>
      <ProfileContent />
    </AuthGuard>
  );
}
