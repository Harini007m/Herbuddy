'use client';

import { useState, useEffect } from 'react';
import AuthGuard from '../../components/AuthGuard';
import { api } from '../../utils/api';

function ReportsContent() {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Generator form
  const [start, setStart] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() - 30);
    return d.toISOString().split('T')[0];
  });
  const [end, setEnd] = useState(() => new Date().toISOString().split('T')[0]);
  const [variant, setVariant] = useState('patient');
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    async function loadReports() {
      try {
        const data = await api.getReports();
        setReports(data);
      } catch (err) {
        setError(err.message || 'Error loading reports');
      } finally {
        setLoading(false);
      }
    }
    loadReports();
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (new Date(start) >= new Date(end)) {
      alert('Start date must be before end date.');
      return;
    }

    setGenerating(true);
    try {
      const newReport = await api.generateReport(start, end, variant);
      setReports([newReport, ...reports]);
      alert('Report compiled successfully! You can download it now.');
    } catch (err) {
      alert(err.message || 'Error generating report');
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = (reportId) => {
    const downloadUrl = api.downloadReportUrl(reportId);
    window.open(downloadUrl, '_blank');
  };

  return (
    <div style={{ paddingBottom: '30px' }}>
      <h1 style={{ marginBottom: '4px' }}>Clinical Reports</h1>
      <p style={{ color: 'var(--color-ink-muted)', marginBottom: '24px', fontSize: '14px' }}>Compile printable health summaries of your cycle metrics, symptoms, and risk screenings.</p>

      {/* Generate Report Form */}
      <div className="card">
        <h3 style={{ marginBottom: '16px' }}>Compile New Report</h3>
        <form onSubmit={handleGenerate}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div className="input-group">
              <label className="input-label">Start Date</label>
              <input type="date" className="text-input" value={start} onChange={(e) => setStart(e.target.value)} required />
            </div>
            <div className="input-group">
              <label className="input-label">End Date</label>
              <input type="date" className="text-input" value={end} onChange={(e) => setEnd(e.target.value)} required />
            </div>
          </div>
          <div className="input-group">
            <label className="input-label">Report Format</label>
            <select className="select-input" value={variant} onChange={(e) => setVariant(e.target.value)}>
              <option value="patient">Patient Format (For Me)</option>
              <option value="clinical">Clinical Format (For My Doctor)</option>
            </select>
          </div>
          <button type="submit" className="btn" disabled={generating}>
            {generating ? 'Compiling PDF...' : 'Compile PDF Report'}
          </button>
        </form>
      </div>

      {/* Report List */}
      <h3 style={{ marginTop: '24px', marginBottom: '12px' }}>Compiled Reports</h3>
      
      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '20px' }}>
          <div className="rotating-arc" style={{ width: '30px', height: '30px', border: '3px solid #E7E0D9', borderTopColor: '#5B4A8A', borderRadius: '50%' }}></div>
        </div>
      ) : reports.length === 0 ? (
        <p style={{ color: 'var(--color-ink-muted)' }}>No reports generated yet.</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {reports.map((r) => (
            <div key={r.id} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px', marginBottom: 0 }}>
              <div>
                <p style={{ fontWeight: '500', fontSize: '15px' }}>
                  Report: {new Date(r.period_start).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})} &ndash; {new Date(r.period_end).toLocaleDateString(undefined, {month: 'short', day: 'numeric', year: 'numeric'})}
                </p>
                <p style={{ fontSize: '12px', color: 'var(--color-accent-action)', fontWeight: '600', marginTop: '4px', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                  {r.report_variant || 'patient'} variant
                </p>
                <p style={{ fontSize: '11px', color: 'var(--color-ink-muted)', marginTop: '2px' }}>
                  Compiled on {new Date(r.generated_at).toLocaleDateString()}
                </p>
              </div>
              <button
                onClick={() => handleDownload(r.id)}
                className="btn"
                style={{ width: 'auto', padding: '8px 16px', fontSize: '13px', borderRadius: '8px' }}
              >
                Download PDF
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function Reports() {
  return (
    <AuthGuard>
      <ReportsContent />
    </AuthGuard>
  );
}
