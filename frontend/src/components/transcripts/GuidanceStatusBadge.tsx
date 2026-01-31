interface GuidanceStatusBadgeProps {
  isNew: boolean;
  isReaffirmed: boolean;
}

export default function GuidanceStatusBadge({ isNew, isReaffirmed }: GuidanceStatusBadgeProps) {
  if (isNew) {
    return (
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          padding: '0.125rem 0.5rem',
          borderRadius: '0.25rem',
          fontSize: '0.625rem',
          fontWeight: 700,
          letterSpacing: '0.05em',
          textTransform: 'uppercase',
          backgroundColor: '#dbeafe',
          color: '#1e40af',
        }}
      >
        🆕 New
      </span>
    );
  }

  if (isReaffirmed) {
    return (
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          padding: '0.125rem 0.5rem',
          borderRadius: '0.25rem',
          fontSize: '0.625rem',
          fontWeight: 700,
          letterSpacing: '0.05em',
          textTransform: 'uppercase',
          backgroundColor: '#d1fae5',
          color: '#065f46',
        }}
      >
        ✅ Reaffirmed
      </span>
    );
  }

  return null;
}
