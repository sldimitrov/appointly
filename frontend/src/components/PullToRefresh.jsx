import { useRef, useState } from "react";

const THRESHOLD = 64;

// Wraps the scrollable main content; pulling down from the very top
// triggers onRefresh. Only activates when the container is already
// scrolled to top, so it never fights normal scrolling.
export default function PullToRefresh({ onRefresh, className = "content", children }) {
  const containerRef = useRef(null);
  const startY = useRef(0);
  const pulling = useRef(false);
  const [pullDistance, setPullDistance] = useState(0);
  const [refreshing, setRefreshing] = useState(false);

  function onTouchStart(e) {
    if (containerRef.current && containerRef.current.scrollTop <= 0) {
      startY.current = e.touches[0].clientY;
      pulling.current = true;
    }
  }

  function onTouchMove(e) {
    if (!pulling.current) return;
    const delta = e.touches[0].clientY - startY.current;
    if (delta > 0) setPullDistance(Math.min(delta * 0.5, 90));
  }

  async function onTouchEnd() {
    if (!pulling.current) return;
    pulling.current = false;
    if (pullDistance > THRESHOLD) {
      setRefreshing(true);
      await onRefresh();
      setRefreshing(false);
    }
    setPullDistance(0);
  }

  const indicatorHeight = refreshing ? 48 : pullDistance;

  return (
    <div
      ref={containerRef}
      className={className}
      onTouchStart={onTouchStart}
      onTouchMove={onTouchMove}
      onTouchEnd={onTouchEnd}
    >
      <div
        className="pull-indicator"
        style={{ height: indicatorHeight, opacity: indicatorHeight > 8 ? 1 : 0 }}
      >
        <span className={`spinner ${refreshing ? "spin" : ""}`} />
      </div>
      {children}
    </div>
  );
}
