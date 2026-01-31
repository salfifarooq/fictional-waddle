interface SentimentIndicatorProps {
  sentiment: 'positive' | 'neutral' | 'negative' | 'mixed' | null;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
}

export default function SentimentIndicator({
  sentiment,
  size = 'md',
  showLabel = false
}: SentimentIndicatorProps) {
  if (!sentiment) return null;

  const getSentimentConfig = () => {
    switch (sentiment) {
      case 'positive':
        return {
          color: '#10b981',
          bgColor: '#d1fae5',
          label: 'Positive',
          icon: '↑'
        };
      case 'negative':
        return {
          color: '#ef4444',
          bgColor: '#fee2e2',
          label: 'Negative',
          icon: '↓'
        };
      case 'mixed':
        return {
          color: '#f59e0b',
          bgColor: '#fef3c7',
          label: 'Mixed',
          icon: '~'
        };
      default:
        return {
          color: '#6b7280',
          bgColor: '#f3f4f6',
          label: 'Neutral',
          icon: '→'
        };
    }
  };

  const config = getSentimentConfig();
  const sizeMap = { sm: 6, md: 8, lg: 10 };
  const dotSize = sizeMap[size];

  if (showLabel) {
    return (
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.375rem',
          padding: '0.25rem 0.625rem',
          borderRadius: '9999px',
          fontSize: '0.75rem',
          fontWeight: 600,
          backgroundColor: config.bgColor,
          color: config.color,
        }}
      >
        <span style={{ fontSize: '0.875rem' }}>{config.icon}</span>
        {config.label}
      </span>
    );
  }

  return (
    <span
      style={{
        display: 'inline-block',
        width: `${dotSize}px`,
        height: `${dotSize}px`,
        borderRadius: '50%',
        backgroundColor: config.color,
      }}
      title={config.label}
    />
  );
}
