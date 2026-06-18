import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const money = (value) => `$${Number(value).toFixed(2)}`
const shortDate = (value) =>
  new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric' }).format(new Date(`${value}T00:00:00`))

export default function ForecastChart({ data }) {
  const chartData = data.map((item) => ({
    ...item,
    confidenceRange: [item.lower_bound, item.upper_bound],
  }))

  return (
    <ResponsiveContainer width="100%" height={330}>
      <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
        <defs>
          <linearGradient id="forecastFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#fbbf24" stopOpacity={0.35} />
            <stop offset="95%" stopColor="#fbbf24" stopOpacity={0.02} />
          </linearGradient>
        </defs>
        <CartesianGrid stroke="#ffffff0d" vertical={false} />
        <XAxis dataKey="date" tickFormatter={shortDate} stroke="#71717a" tickLine={false} axisLine={false} minTickGap={28} />
        <YAxis tickFormatter={money} stroke="#71717a" tickLine={false} axisLine={false} domain={['auto', 'auto']} />
        <Tooltip
          labelFormatter={shortDate}
          formatter={(value, name) => {
            if (name === '95% confidence') return [`${money(value[0])} – ${money(value[1])}`, name]
            return [money(value), 'Predicted price']
          }}
          contentStyle={{ background: '#111a16', border: '1px solid #ffffff1a', borderRadius: 12 }}
        />
        <Area type="monotone" dataKey="confidenceRange" name="95% confidence" stroke="none" fill="url(#forecastFill)" />
        <Area type="monotone" dataKey="predicted_price" name="Forecast" stroke="#fbbf24" strokeWidth={2.5} fill="transparent" />
      </AreaChart>
    </ResponsiveContainer>
  )
}
