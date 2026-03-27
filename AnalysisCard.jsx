import React from 'react';

export default function AnalysisCard({ result }) {
  if (!result) return null;
  const { filename, analysis, recommended_users, file_id, s3_url } = result;
  const { keywords = [], intent, confidence, summary, word_count } = analysis || {};

  const confidencePct = Math.round((confidence || 0) * 100);

  return (
    <div className="fade-in" style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* File info */}
      <div className="card accent-glow fade-in">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <div className="section-label">Processed File</div>
            <h3 style={{ fontSize: 20, marginBottom: 4 }}>{filename}</h3>
            <div className="mono text-muted" style={{ fontSize: 11, wordBreak: 'break-all' }}>{s3_url}</div>
          </div>
          <span className="badge badge-green">✓ Analyzed</span>
        </div>

        <hr className="divider" />

        {/* Intent */}
        <div style={{ marginBottom: 20 }}>
          <div className="section-label">Detected Intent / Topic</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
            <span style={{
              fontSize: 18, fontWeight: 700, color: 'var(--accent)',
              background: 'rgba(0,229,255,0.08)', padding: '6px 16px',
              borderRadius: 'var(--radius-sm)', border: '1px solid rgba(0,229,255,0.2)'
            }}>
              {intent}
            </span>
            <div style={{ flex: 1, minWidth: 160 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span className="text-muted" style={{ fontSize: 12 }}>Confidence</span>
                <span className="mono" style={{ fontSize: 12, color: confidencePct > 60 ? 'var(--accent3)' : 'var(--warn)' }}>
                  {confidencePct}%
                </span>
              </div>
              <div className="progress-bar">
                <div className="progress-bar-fill" style={{ width: `${confidencePct}%` }} />
              </div>
            </div>
            <span className="badge badge-gray mono">{word_count} words</span>
          </div>
        </div>

        {/* Summary */}
        <div style={{ marginBottom: 20 }}>
          <div className="section-label">AI Summary</div>
          <div style={{
            background: 'var(--bg-raised)', borderRadius: 'var(--radius-sm)',
            padding: '14px 16px', borderLeft: '3px solid var(--accent2)',
            fontSize: 14, lineHeight: 1.7, color: 'var(--text)'
          }}>
            {summary || 'No summary available.'}
          </div>
        </div>

        {/* Keywords */}
        <div>
          <div className="section-label">Extracted Keywords ({keywords.length})</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {keywords.map((kw, i) => (
              <span key={i} className="keyword-tag">{kw}</span>
            ))}
          </div>
        </div>
      </div>

      {/* Recommended users */}
      {recommended_users?.length > 0 && (
        <div className="card fade-in fade-in-delay-1">
          <div className="section-label">Recommended Access</div>
          <h3 style={{ fontSize: 18, marginBottom: 16 }}>
            Suggested Users <span className="text-muted" style={{ fontSize: 14, fontWeight: 400 }}>({recommended_users.length})</span>
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {recommended_users.map((u) => (
              <UserRow key={u.user_id} user={u} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function UserRow({ user }) {
  const scorePct = Math.round(user.similarity_score * 100);
  const isEdit = user.permission === 'Edit';

  return (
    <div style={{
      display: 'flex', alignItems: 'center', gap: 14, flexWrap: 'wrap',
      padding: '12px 14px', background: 'var(--bg-raised)',
      borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)',
      transition: 'border-color 0.2s',
    }}
      onMouseEnter={e => e.currentTarget.style.borderColor = 'var(--border-hi)'}
      onMouseLeave={e => e.currentTarget.style.borderColor = 'var(--border)'}
    >
      {/* Avatar */}
      <div style={{
        width: 38, height: 38, borderRadius: '50%', flexShrink: 0,
        background: `linear-gradient(135deg, var(--accent2), var(--accent))`,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontWeight: 700, fontSize: 14, color: '#fff'
      }}>
        {user.name.split(' ').map(n => n[0]).join('').slice(0, 2)}
      </div>

      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 600, fontSize: 14 }}>{user.name}</div>
        <div className="text-muted" style={{ fontSize: 12 }}>{user.role}</div>
      </div>

      {/* Score bar */}
      <div style={{ width: 80, textAlign: 'right' }}>
        <div className="mono" style={{ fontSize: 11, color: 'var(--accent)', marginBottom: 3 }}>
          {scorePct}% match
        </div>
        <div className="progress-bar" style={{ height: 3 }}>
          <div className="progress-bar-fill" style={{ width: `${scorePct}%` }} />
        </div>
      </div>

      <span className={`badge ${isEdit ? 'badge-amber' : 'badge-cyan'}`}>
        {isEdit ? '✏ Edit' : '👁 View'}
      </span>
    </div>
  );
}
