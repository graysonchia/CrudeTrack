const models = [
  { id: 'arima', label: 'ARIMA' },
  { id: 'xgboost', label: 'XGBoost' },
  { id: 'lstm', label: 'LSTM' },
]

export default function ModelSelector({ value, onChange, disabled = false }) {
  return (
    <div className="inline-flex rounded-xl border border-white/10 bg-black/20 p-1" aria-label="Forecast model">
      {models.map((model) => (
        <button
          key={model.id}
          type="button"
          disabled={disabled}
          onClick={() => onChange(model.id)}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
            value === model.id
              ? 'bg-emerald-400 text-emerald-950 shadow-lg shadow-emerald-950/30'
              : 'text-zinc-400 hover:bg-white/5 hover:text-white'
          } disabled:cursor-wait disabled:opacity-60`}
        >
          {model.label}
        </button>
      ))}
    </div>
  )
}
