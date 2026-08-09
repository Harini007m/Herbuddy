'use client';

import { useState, useEffect } from 'react';
import { api } from '../utils/api';

export default function AuthGuard({ children }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoginView, setIsLoginView] = useState(true);
  
  // Auth Form State
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [isForgotPassword, setIsForgotPassword] = useState(false);

  // Onboarding Setup State
  const [isOnboarding, setIsOnboarding] = useState(false);
  const [age, setAge] = useState('');
  const [avgCycle, setAvgCycle] = useState('28');
  const [avgPeriod, setAvgPeriod] = useState('5');
  const [healthGoals, setHealthGoals] = useState([]);
  const [knownConditions, setKnownConditions] = useState([]);

  useEffect(() => {
    const token = localStorage.getItem('herbuddy_token');
    if (token) {
      setIsAuthenticated(true);
    }
    setIsLoading(false);
  }, []);

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isLoginView) {
        const data = await api.login(email, password);
        localStorage.setItem('herbuddy_token', data.access_token);
        localStorage.setItem('herbuddy_user_id', data.user_id);
        setIsAuthenticated(true);
      } else {
        const user = await api.register(email, password);
        // Automatically login
        const data = await api.login(email, password);
        localStorage.setItem('herbuddy_token', data.access_token);
        localStorage.setItem('herbuddy_user_id', data.user_id);
        
        // Trigger Onboarding Setup
        setIsOnboarding(true);
      }
    } catch (err) {
      setError(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const handleForgotPasswordSubmit = (e) => {
    e.preventDefault();
    alert(`A password reset link has been dispatched to ${email}! (Mock flow)`);
    setIsForgotPassword(false);
  };

  const handleOnboardingSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.updateProfile({
        age: age ? parseInt(age) : null,
        average_cycle_length: avgCycle ? parseInt(avgCycle) : null,
        average_period_length: avgPeriod ? parseInt(avgPeriod) : null,
        health_goals: healthGoals,
        known_conditions: knownConditions
      });
      setIsOnboarding(false);
      setIsAuthenticated(true);
      window.location.reload();
    } catch (err) {
      setError(err.message || 'Failed to save health profile');
    } finally {
      setLoading(false);
    }
  };

  const toggleGoal = (goal) => {
    if (healthGoals.includes(goal)) {
      setHealthGoals(healthGoals.filter(g => g !== goal));
    } else {
      setHealthGoals([...healthGoals, goal]);
    }
  };

  const toggleCondition = (condition) => {
    if (knownConditions.includes(condition)) {
      setKnownConditions(knownConditions.filter(c => c !== condition));
    } else {
      setKnownConditions([...knownConditions, condition]);
    }
  };

  if (isLoading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80vh' }}>
        <div className="rotating-arc" style={{ width: '40px', height: '40px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
      </div>
    );
  }

  if (isOnboarding) {
    return (
      <div style={{ padding: '20px' }}>
        <h2 style={{ fontFamily: 'var(--font-display)', marginBottom: '10px' }}>Let's customize HERBUDDY</h2>
        <p style={{ color: 'var(--color-ink-muted)', marginBottom: '24px' }}>This helps us tune cycle predictions and risk analysis for your body.</p>
        
        <form onSubmit={handleOnboardingSubmit}>
          <div className="input-group">
            <label className="input-label">Your Age (optional)</label>
            <input type="number" className="text-input" value={age} onChange={(e) => setAge(e.target.value)} placeholder="e.g. 24" />
          </div>

          <div className="input-group">
            <label className="input-label">Average Cycle Length (days)</label>
            <input type="number" className="text-input" value={avgCycle} onChange={(e) => setAvgCycle(e.target.value)} required />
          </div>

          <div className="input-group">
            <label className="input-label">Average Period Length (days)</label>
            <input type="number" className="text-input" value={avgPeriod} onChange={(e) => setAvgPeriod(e.target.value)} required />
          </div>

          <div className="input-group">
            <label className="input-label">What are your health goals?</label>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {['track_cycle', 'understand_symptoms', 'monitor_condition', 'general_wellness'].map((goal) => {
                const isSelected = healthGoals.includes(goal);
                return (
                  <button
                    key={goal}
                    type="button"
                    onClick={() => toggleGoal(goal)}
                    style={{
                      padding: '8px 14px',
                      borderRadius: '20px',
                      border: '1px solid var(--color-line)',
                      background: isSelected ? 'var(--color-accent-action)' : 'var(--color-surface)',
                      color: isSelected ? '#FFFFFF' : 'var(--color-ink)',
                      fontSize: '13px',
                      cursor: 'pointer'
                    }}
                  >
                    {goal.replace('_', ' ').toUpperCase()}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="input-group">
            <label className="input-label">Do you have any known conditions?</label>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {['pcos', 'anemia', 'thyroid'].map((cond) => {
                const isSelected = knownConditions.includes(cond);
                return (
                  <button
                    key={cond}
                    type="button"
                    onClick={() => toggleCondition(cond)}
                    style={{
                      padding: '8px 14px',
                      borderRadius: '20px',
                      border: '1px solid var(--color-line)',
                      background: isSelected ? 'var(--color-accent-action)' : 'var(--color-surface)',
                      color: isSelected ? '#FFFFFF' : 'var(--color-ink)',
                      fontSize: '13px',
                      cursor: 'pointer'
                    }}
                  >
                    {cond.toUpperCase()}
                  </button>
                );
              })}
            </div>
          </div>

          {error && <p style={{ color: 'var(--color-phase-menstrual)', marginBottom: '16px', fontSize: '14px' }}>{error}</p>}

          <button type="submit" className="btn" disabled={loading}>
            {loading ? 'Saving Profile...' : 'Complete Onboarding'}
          </button>
        </form>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div style={{ padding: '40px 20px', display: 'flex', flexDirection: 'column', minHeight: '80vh', justifyContent: 'center' }}>
        <div style={{ textAlign: 'center', marginBottom: '40px' }}>
          <h1 style={{ fontFamily: 'var(--font-display)', color: 'var(--color-accent-action)', fontSize: '38px' }}>HERBUDDY</h1>
          <p style={{ color: 'var(--color-ink-muted)' }}>AI-Powered Women's Health & Wellness Companion</p>
        </div>

        <div className="card">
          {isForgotPassword ? (
            <>
              <h2 style={{ marginBottom: '20px', textAlign: 'center' }}>Reset Password</h2>
              <form onSubmit={handleForgotPasswordSubmit}>
                <div className="input-group">
                  <label className="input-label">Email Address</label>
                  <input
                    type="email"
                    className="text-input"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    placeholder="you@example.com"
                  />
                </div>
                <button type="submit" className="btn" style={{ marginBottom: '14px' }}>
                  Send Reset Link
                </button>
                <div style={{ textAlign: 'center' }}>
                  <span
                    onClick={() => setIsForgotPassword(false)}
                    style={{ color: 'var(--color-accent-action)', cursor: 'pointer', fontSize: '14px', fontWeight: '500' }}
                  >
                    Back to Login
                  </span>
                </div>
              </form>
            </>
          ) : (
            <>
              <h2 style={{ marginBottom: '20px', textAlign: 'center' }}>{isLoginView ? 'Welcome Back' : 'Create Account'}</h2>
              
              <form onSubmit={handleAuthSubmit}>
                <div className="input-group">
                  <label className="input-label">Email Address</label>
                  <input
                    type="email"
                    className="text-input"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    placeholder="you@example.com"
                  />
                </div>
                
                <div className="input-group">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                    <label className="input-label" style={{ margin: 0 }}>Password</label>
                    {isLoginView && (
                      <span
                        onClick={() => setIsForgotPassword(true)}
                        style={{ color: 'var(--color-ink-muted)', cursor: 'pointer', fontSize: '13px' }}
                      >
                        Forgot?
                      </span>
                    )}
                  </div>
                  <input
                    type="password"
                    className="text-input"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    placeholder="••••••••"
                  />
                </div>

                {error && <p style={{ color: 'var(--color-phase-menstrual)', marginBottom: '16px', fontSize: '14px' }}>{error}</p>}

                <button type="submit" className="btn" disabled={loading}>
                  {loading ? 'Authenticating...' : isLoginView ? 'Sign In' : 'Sign Up'}
                </button>
              </form>

              <div style={{ textAlign: 'center', marginTop: '20px' }}>
                <span
                  onClick={() => setIsLoginView(!isLoginView)}
                  style={{ color: 'var(--color-accent-action)', cursor: 'pointer', fontSize: '14px', fontWeight: '500' }}
                >
                  {isLoginView ? "Don't have an account? Sign Up" : 'Already have an account? Sign In'}
                </span>
              </div>
            </>
          )}
        </div>
      </div>
    );
  }

  return children;
}
