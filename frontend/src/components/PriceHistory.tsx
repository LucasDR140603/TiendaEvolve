import { getPriceHistory, type PriceChange } from "../api"
import { formatDate, formatDay, formatPrice, formatTime } from "../format"
import { useData } from "../useData"
const WIDTH = 640
const HEIGHT = 190
const PAD = { left: 68, right: 16, top: 18, bottom: 34 }
const BREATHING_ROOM = 0.18
type Point = { x: number; cents: number }
function scale(history: PriceChange[]) {
    const prices = history.flatMap((c) => [c.previous_price_cents, c.price_cents]);
    const lowest = Math.min(...prices);
    const highest = Math.max(...prices);
    const room = Math.max(1, (highest - lowest) * BREATHING_ROOM);
    const bottom = lowest - room;
    const top = highest + room;
    const times = history.map((c) => new Date(c.changed_at).getTime());
    const span = times[times.length - 1]! - times[0]!;

    const at = (index: number) =>
        span > 0
        ? (times[index]! - times[0]!) / span
        : history.length > 1
            ? index / (history.length - 1)
            : 0;

        const points: Point[] = history.flatMap((change, index) => [
            { x: at(index), cents: change.previous_price_cents },
            { x: at(index), cents: change.price_cents },
        ]);

    return { points, at, lowest, highest, bottom, top };
}
export default function PriceHistory({ productId }: { productId: number }) {
    const state = useData(() => getPriceHistory(productId), [productId]);

    if (state.phase === "loading") {
        return <p className="price-history-note">Loading price history…</p>;
    }

    if (state.phase === "error") {
        return <p className="price-history-note">Price history unavailable right now.</p>;
    }

    if (state.data.length === 0) {
        return <p className="price-history-note">This product has not changed price yet.</p>;
    }

    const { points, at, lowest, highest, bottom, top } = scale(state.data);
    const x = (share: number) => PAD.left + share * (WIDTH - PAD.left - PAD.right);
    const y = (cents: number) =>
    PAD.top + (1 - (cents - bottom) / (top - bottom)) * (HEIGHT - PAD.top - PAD.bottom);

    const line = points.map((point) => `${x(point.x)},${y(point.cents)}`).join(" ");
    const last = points[points.length - 1]!.cents;
    const area = `${x(0)},${y(bottom)} ${line} ${x(1)},${y(last)} ${x(1)},${y(bottom)}`;
    const floor = HEIGHT - PAD.bottom;
    const fadeId = `price-fade-${productId}`;

    const started = state.data[0]!.previous_price_cents;
    const ended = state.data[state.data.length - 1];

    const sameDay = formatDay(state.data[0]!.changed_at) === formatDay(ended!.changed_at);
    const firstLabel = sameDay ? formatDate(state.data[0]!.changed_at) : formatDay(state.data[0]!.changed_at);
    const lastLabel = sameDay ? formatTime(ended!.changed_at) : formatDay(ended!.changed_at);

    return (
        <section className="price-history">
            <h3 id="price-history-caption">Price history</h3>

            <svg
                className="price-chart"
                viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
                role="img"
                aria-label={
                `Price from ${formatPrice(started)} to ${formatPrice(ended!.price_cents)} over ` +
                `${state.data.length} ${state.data.length === 1 ? "change" : "changes"}, ` +
                `between ${formatDate(state.data[0]!.changed_at)} and ` +
                `${formatDate(ended!.changed_at)}.`
                }
            >
            <defs>
            <linearGradient id={fadeId} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" className="price-chart-fade-top" />
                <stop offset="100%" className="price-chart-fade-bottom" />
            </linearGradient>
            </defs>
            {[
            { cents: highest, kind: "high" },
            { cents: lowest, kind: "low" },
            ].map(({ cents, kind }) => (
            <g key={cents}>
                <line
                className={`price-chart-grid price-chart-grid-${kind}`}
                x1={PAD.left}
                x2={WIDTH - PAD.right}
                y1={y(cents)}
                y2={y(cents)}
                />
                <text
                className={`price-chart-tick price-chart-tick-${kind}`}
                x={PAD.left - 12}
                y={y(cents) + 4}
                textAnchor="end"
                >
                {formatPrice(cents)}
                </text>
            </g>
            ))}

            <polygon className="price-chart-area" points={area} fill={`url(#${fadeId})`} />
            <polyline className="price-chart-line" points={line} />
            {state.data.map((change, index) => (
            <circle
                key={`${change.changed_at}-${change.price_cents}`}
                className="price-chart-dot"
                cx={x(at(index))}
                cy={y(change.price_cents)}
                r="3.5"
            >
                <title>
                {`${formatDate(change.changed_at)}: ${formatPrice(change.previous_price_cents)} → ${formatPrice(change.price_cents)}`}
                </title>
            </circle>
            ))}
            {lowest !== highest &&
            [
                { cents: lowest, kind: "low", name: "Lowest" },
                { cents: highest, kind: "high", name: "Highest" },
            ].map(({ cents, kind, name }) => {
                const reached = points.find((point) => point.cents === cents)!;
                return (
                <circle
                    key={kind}
                    className={`price-chart-mark price-chart-mark-${kind}`}
                    cx={x(reached.x)}
                    cy={y(cents)}
                    r="5"
                >
                    <title>{`${name} price: ${formatPrice(cents)}`}</title>
                </circle>
                );
            })}

            <text className="price-chart-tick" x={PAD.left} y={floor + 22}>
            {firstLabel}
            </text>
            <text className="price-chart-tick" x={WIDTH - PAD.right} y={floor + 22} textAnchor="end">
            {lastLabel}
            </text>
        </svg>

        <p className="price-history-note">
            Lowest <b className="price-chart-tick-low">{formatPrice(lowest)}</b> · Highest{" "}
            <b className="price-chart-tick-high">{formatPrice(highest)}</b> — axis not from
            zero, so small changes stay visible.
        </p>
        <table className="visually-hidden" aria-labelledby="price-history-caption">
            <thead>
            <tr>
                <th scope="col">Date</th>
                <th scope="col">Before</th>
                <th scope="col">After</th>
            </tr>
            </thead>
            <tbody>
            {state.data.map((change) => (
                <tr key={`${change.changed_at}-${change.previous_price_cents}-${change.price_cents}`}>
                <td>{formatDate(change.changed_at)}</td>
                <td>{formatPrice(change.previous_price_cents)}</td>
                <td>{formatPrice(change.price_cents)}</td>
                </tr>
            ))}
            </tbody>
        </table>
        </section>
    );
}