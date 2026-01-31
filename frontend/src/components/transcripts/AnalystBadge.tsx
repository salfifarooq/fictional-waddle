interface AnalystBadgeProps {
  name: string;
  firm?: string | null;
  size?: 'sm' | 'md' | 'lg';
}

export default function AnalystBadge({ name, firm, size = 'md' }: AnalystBadgeProps) {
  const sizeStyles = {
    sm: { padding: '0.25rem 0.5rem', fontSize: '0.75rem' },
    md: { padding: '0.375rem 0.75rem', fontSize: '0.875rem' },
    lg: { padding: '0.5rem 1rem', fontSize: '1rem' }
  };

  const style = sizeStyles[size];

  return (
    <div
      style={{
        display: 'inline-flex',
        flexDirection: 'column',
        gap: '0.125rem',
        padding: style.padding,
        borderRadius: '0.5rem',
        backgroundColor: '#f3f4f6',
        border: '1px solid #e5e7eb',
      }}
    >
      <span
        style={{
          fontSize: style.fontSize,
          fontWeight: 600,
          color: '#1f2937',
        }}
      >
        {name}
      </span>
      {firm && (
        <span
          style={{
            fontSize: `calc(${style.fontSize} * 0.85)`,
            color: '#6b7280',
          }}
        >
          {firm}
        </span>
      )}
    </div>
  );
}
