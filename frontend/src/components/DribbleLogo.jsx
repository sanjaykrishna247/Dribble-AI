/** Dribble AI - River Fusion Logo (Custom SVG).
 *  The letter "D" shaped like a flowing river curve.
 *  Minimal, tech-forward design.
 */
import React from 'react';

export default function DribbleLogo({ size = 32, glow = true, style = {} }) {
    const glowFilter = glow ? 'drop-shadow(0 0 8px rgba(59,130,246,0.5))' : 'none';

    return (
        <svg
            width={size}
            height={size}
            viewBox="0 0 64 64"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            style={{ filter: glowFilter, ...style }}
        >
            {/* Background circle with subtle gradient */}
            <defs>
                <linearGradient id="river-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#3B82F6" />
                    <stop offset="50%" stopColor="#6366F1" />
                    <stop offset="100%" stopColor="#8B5CF6" />
                </linearGradient>
                <linearGradient id="river-flow" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#60A5FA" />
                    <stop offset="100%" stopColor="#A78BFA" />
                </linearGradient>
            </defs>

            {/* Outer ring / orbit */}
            <circle cx="32" cy="32" r="30" stroke="url(#river-grad)" strokeWidth="2" opacity="0.3" />

            {/* The "D" — shaped like a river curve */}
            {/* Vertical stem of the D */}
            <path
                d="M20 14 L20 50"
                stroke="url(#river-grad)"
                strokeWidth="4.5"
                strokeLinecap="round"
            />

            {/* River curve forming the belly of the D */}
            <path
                d="M20 14 C20 14, 28 12, 36 16 C44 20, 48 28, 46 34 C44 40, 38 48, 28 50 C24 51, 20 50, 20 50"
                stroke="url(#river-grad)"
                strokeWidth="4.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                fill="none"
            />

            {/* Inner flowing river detail — the "fusion" element */}
            <path
                d="M24 22 C30 20, 36 24, 38 30 C40 36, 34 42, 26 44"
                stroke="url(#river-flow)"
                strokeWidth="2.5"
                strokeLinecap="round"
                fill="none"
                opacity="0.7"
            />

            {/* Tiny flow dots — data particles in the river */}
            <circle cx="30" cy="22" r="1.8" fill="#60A5FA" opacity="0.9" />
            <circle cx="38" cy="30" r="1.5" fill="#818CF8" opacity="0.7" />
            <circle cx="30" cy="40" r="1.8" fill="#A78BFA" opacity="0.8" />
        </svg>
    );
}
