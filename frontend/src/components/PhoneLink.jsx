import { useRef, useState } from "react";

// Tap dials the number; press-and-hold (~550ms) copies it instead.
export default function PhoneLink({ phone }) {
  const pressTimer = useRef(null);
  const longPressed = useRef(false);
  const [copied, setCopied] = useState(false);

  function startPress() {
    longPressed.current = false;
    pressTimer.current = setTimeout(() => {
      longPressed.current = true;
      navigator.clipboard?.writeText(phone).then(() => {
        setCopied(true);
        setTimeout(() => setCopied(false), 1500);
      });
    }, 550);
  }

  function cancelPress() {
    if (pressTimer.current) clearTimeout(pressTimer.current);
  }

  function handleClick(e) {
    e.stopPropagation();
    if (longPressed.current) e.preventDefault(); // was a long-press copy, don't also dial
  }

  return (
    <a
      href={`tel:${phone}`}
      className="phone-link"
      onPointerDown={(e) => {
        e.stopPropagation();
        startPress();
      }}
      onPointerUp={cancelPress}
      onPointerLeave={cancelPress}
      onClick={handleClick}
    >
      {phone}
      {copied && <span className="copied-tag">Копирано</span>}
    </a>
  );
}
