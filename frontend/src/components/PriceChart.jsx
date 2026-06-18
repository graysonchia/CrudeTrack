import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const money = (value) => `$${Number(value).toFixed(2)}`
const shortDate = (value) =>
  new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric' }).format(new Date(`${value}T00:00:00`))

export default function PriceChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height={330}>
      <LineChart data={data} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
        <CartesianGrid stroke="#ffffff0d" vertical={false} />
        <XAxis dataKey="date" tickFormatter={shortDate} stroke="#71717a" tickLine={false} axisLine={false} minTickGap={35} />
        <YAxis tickFormatter={money} stroke="#71717a" tickLine={false} axisLine={false} domain={['auto', 'auto']} />
        <Tooltip
          labelFormatter={shortDate}
          formatter={(value) => [money(value), 'Brent close']}
          contentStyle={{ background: '#111a16', border: '1px solid #ffffff1a', borderRadius: 12 }}
        />
        <Line type="monotone" dataKey="close" stroke="#34d399" strokeWidth={2.5} dot={false} activeDot={{ r: 4 }} />
      </LineChart>
    </ResponsiveContainer>
  )
}
