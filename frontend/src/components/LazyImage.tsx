import React, { useRef, useState, useEffect } from 'react';

export default function LazyImage({ src, alt, className }: { src: string; alt: string; className?: string }) {
  const [visible, setVisible] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const obs = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setVisible(true);
        obs.disconnect();
      }
    });
    if (ref.current) obs.observe(ref.current);
    return () => obs.disconnect();
  }, []);

  return (
    <div ref={ref} className={className}>
      {visible && (
        <picture>
          <source type="image/avif" srcSet={`${src}.avif`} />
          <source type="image/webp" srcSet={`${src}.webp`} />
          <img src={`${src}.jpg`} alt={alt} className="w-full h-auto" />
        </picture>
      )}
    </div>
  );
}
