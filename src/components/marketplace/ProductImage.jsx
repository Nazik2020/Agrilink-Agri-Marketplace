import { useState } from "react";

export default function ProductImage({ src, fallbackSrc, alt, className }) {
  const [failedPrimary, setFailedPrimary] = useState(null);
  const [failedFallback, setFailedFallback] = useState(null);
  const primarySrc = src && src !== failedPrimary ? src : null;
  const displaySrc = primarySrc || (fallbackSrc !== failedFallback ? fallbackSrc : null);

  if (!displaySrc) {
    return (
      <div className={`${className} grid place-items-center bg-gray-100 text-center text-sm text-gray-600`}>
        Photo unavailable
      </div>
    );
  }

  return (
    <img
      src={displaySrc}
      alt={alt}
      className={className}
      onError={() => {
        if (primarySrc) setFailedPrimary(primarySrc);
        else setFailedFallback(displaySrc);
      }}
    />
  );
}
