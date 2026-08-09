'use client';

import { useState, useEffect } from 'react';
import AuthGuard from '../../components/AuthGuard';
import { api } from '../../utils/api';

function InsightsContent() {
  const [risks, setRisks] = useState([]);
  const [patterns, setPatterns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadData() {
      try {
        const riskData = await api.getRiskAssessment();
        setRisks(riskData);
        const patternData = await api.getPatternInsights();
        setPatterns(patternData);
      } catch (err) {
        setError(err.message || 'Error loading risk assessments');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const getRiskExplanation = (condition, band) => {
    if (band === 'insufficient_data') {
      return "Track at least one cycle start date or several daily symptom logs to initialize risk scanning.";
    }

    const explanations = {
      anemia: {
        low: "Your logged flow intensity and symptoms suggest a normal hemoglobin balance. Continue logging to verify trends.",
        moderate: "Some indicators (like heavy flows or occasional fatigue) are elevated. This is not an diagnosis, but worth noting.",
        elevated: "Several markers (persistent heavy cycles, fatigue, dizziness) align with iron deficiency indicators. We strongly suggest mentioning this to a primary care doctor."
      },
      pcos: {
        low: "Cycle regularity and skin symptoms indicate standard hormone activity. Keep tracking to identify any shifts.",
        moderate: "Minor cycles irregularities or secondary hormonal skin changes are logged. Monitor updates in your logs.",
        elevated: "Your cycle length variation is high, and/or symptoms (acne/bloating) are elevated. This is a common pattern; we suggest consulting an OB/GYN."
      },
      hormonal_imbalance: {
        low: "Your logs show typical cycle rhythms and mood severity scales.",
        moderate: "Your symptoms indicate slight hormonal fluctuations. This is standard in luteal/menstrual phases.",
        elevated: "Multiple shifts in cycle length, severe mood changes, or skin fluctuations suggest active hormone imbalances. Discussing these trends with an endocrinologist or gynecologist is recommended."
      }
    };

    return explanations[condition]?.[band] || "Assessment calculated.";
  };

  const getRiskClass = (band) => {
    if (band === 'low') return 'risk-low';
    if (band === 'moderate') return 'risk-moderate';
    if (band === 'elevated') return 'risk-elevated';
    return 'risk-insufficient';
  };

  return (
    <div style={{ paddingBottom: '30px' }}>
      <h1 style={{ marginBottom: '4px' }}>Reproductive Insights</h1>
      <p style={{ color: 'var(--color-ink-muted)', marginBottom: '24px', fontSize: '14px' }}>
        Real-time analysis of cycle irregularities, flow metrics, and logs to check wellness markers.
      </p>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '40px' }}>
          <div className="rotating-arc" style={{ width: '40px', height: '40px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
        </div>
      ) : (
        <div>
          {/* Risk assessment cards */}
          {risks.map((risk) => {
            const conditionTitle = risk.condition_type.replace('_', ' ').toUpperCase();
            const riskClass = getRiskClass(risk.risk_band);
            
            return (
              <div key={risk.id} className="card" style={{ padding: '24px', marginBottom: '20px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <h3 style={{ margin: 0, fontFamily: 'var(--font-display)', fontSize: '20px' }}>{conditionTitle}</h3>
                  <span className={`phase-badge ${riskClass}`} style={{ fontWeight: '600', padding: '6px 12px', fontSize: '12px' }}>
                    {risk.risk_band.toUpperCase()}
                  </span>
                </div>

                <p style={{ fontSize: '14px', lineHeight: '1.5', color: 'var(--color-ink)', marginBottom: '16px' }}>
                  {getRiskExplanation(risk.condition_type, risk.risk_band)}
                </p>

                {risk.risk_band !== 'insufficient_data' && (
                  <div style={{ borderTop: '1px solid var(--color-line)', paddingTop: '16px', marginTop: '12px' }}>
                    <p style={{ fontSize: '12px', fontWeight: '600', color: 'var(--color-ink-muted)', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '8px' }}>
                      Contributing Factors
                    </p>
                    <ul style={{ paddingLeft: '18px', margin: 0, color: 'var(--color-ink-muted)', fontSize: '13px', lineHeight: '1.4' }}>
                      {risk.contributing_factors.map((factor, index) => (
                        <li key={index} style={{ marginBottom: '6px' }}>{factor.factor}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            );
          })}

          {/* Pattern Insights Section (Clinical timing correlation) */}
          {patterns.length > 0 && (
            <div style={{ marginTop: '30px' }}>
              <h2 style={{ fontSize: '20px', fontFamily: 'var(--font-display)', marginBottom: '12px' }}>Symptom Pattern Clustering</h2>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {patterns.map((pat) => (
                  <div key={pat.id} className="card" style={{ padding: '18px', borderColor: 'var(--color-line)', backgroundColor: '#FFFFFF', display: 'flex', gap: '12px', alignItems: 'flex-start' }}>
                    <span style={{ fontSize: '18px', color: 'var(--color-accent-action)' }}>💡</span>
                    <div>
                      <p style={{ fontSize: '14px', color: 'var(--color-ink)', fontWeight: '500', lineHeight: '1.4' }}>
                        {pat.description}
                      </p>
                      <p style={{ fontSize: '12px', color: 'var(--color-ink-muted)', marginTop: '4px' }}>
                        You might notice this timing correlation repeats consistently.
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* General Medical Disclaimer */}
          <div className="card" style={{ border: '1px solid var(--color-line)', backgroundColor: '#FAF7F4', marginTop: '30px' }}>
            <h3 style={{ fontSize: '15px', color: 'var(--color-ink)' }}>⚠️ Clinical Screening Disclaimer</h3>
            <p style={{ fontSize: '12px', color: 'var(--color-ink-muted)', lineHeight: '1.4', marginTop: '6px' }}>
              HERBUDDY uses rule-based models designed to identify reproductive health patterns based on your logs.
              These risk bands are screening indicators to support clinical conversations and early awareness.
              They are <b>not</b> diagnostic tools. If you are experiencing concerning symptoms, please schedule an appointment with a licensed medical professional.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

export default function Insights() {
  return (
    <AuthGuard>
      <InsightsContent />
    </AuthGuard>
  );
}
