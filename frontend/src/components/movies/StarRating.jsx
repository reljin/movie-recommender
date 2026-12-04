import { useState } from 'react';
import { Star } from 'lucide-react';

export default function StarRating({
  value,
  onChange,
  disabled = false,
  size = 'md',
}) {
  const [hoverValue, setHoverValue] = useState(0);
  const activeValue = hoverValue || value || 0;
  const iconClass = size === 'sm' ? 'h-4 w-4' : 'h-5 w-5';

  return (
    <div
      className="inline-flex items-center gap-1"
      onMouseLeave={() => setHoverValue(0)}
      role="group"
      aria-label="Movie rating out of 5 stars"
    >
      {[1, 2, 3, 4, 5].map((star) => {
        const filled = star <= activeValue;
        return (
          <button
            key={star}
            type="button"
            disabled={disabled}
            onMouseEnter={() => !disabled && setHoverValue(star)}
            onClick={() => onChange?.(value === star ? null : star)}
            title={
              value === star ? `Clear ${star}-star rating` : `Rate ${star} out of 5`
            }
            className={`rounded p-0.5 transition-transform hover:scale-110 focus:outline-none focus:ring-2 focus:ring-amber-400/60 disabled:cursor-not-allowed disabled:opacity-50 ${
              filled ? 'text-amber-400' : 'text-slate-600 hover:text-slate-400'
            }`}
          >
            <Star
              className={iconClass}
              fill={filled ? 'currentColor' : 'none'}
              strokeWidth={1.8}
            />
          </button>
        );
      })}
      {value ? (
        <span className="ml-1 text-xs font-medium text-amber-300">{value}/5</span>
      ) : (
        <span className="ml-1 text-xs text-slate-500">Unrated</span>
      )}
    </div>
  );
}
