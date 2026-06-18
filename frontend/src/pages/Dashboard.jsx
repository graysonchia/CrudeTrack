import { useEffect, useMemo, useState } from 'react'
import { Activity, Database, Droplets } from 'lucide-react'

import ForecastChart from '../components/ForecastChart'
import KPICard from '../components/KPICard'
import ModelSelector from '../components/ModelSelector'
import PriceChart from '../components/PriceChart'
import { getForecast, getModelMetrics, getPrices } from '../services/api'

export default function Dashboard() {
  const [prices, setPrices] = useState([])
  const [forecast, setForecast] = useState([])
  const [model, setModel] = useState('xgboost')
  const [modelMetrics, setModelMetrics] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getPrices()
      .then(setPrices)
      .catch((requestError) => setError(requestError.response?.data?.detail || requestError.message))
    getModelMetrics().then(setModelMetrics).catch(() => setModelMetrics({}))
  }, [])

  useEffect(() => {
    let active = true
    getForecast(model)
      .then((data) => {
        if (active) setForecast(data)
      })
      .catch((requestError) => {
        if (active) {
          setForecast([])
          setError(requestError.response?.data?.detail || requestError.message)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [model])

  const changeModel = (nextModel) => {
    setLoading(true)
    setError('')
    setModel(nextModel)
  }

  const recentPrices = useMemo(() => prices.slice(-90), [prices])
  const currentPrice = prices.at(-1)?.close
  const predictedChange = currentPrice && forecast.length
    ? ((forecast.at(-1).predicted_price - currentPrice) / currentPrice) * 100
    : null

  return (
    <main className="min-h-screen bg-[radial-gradient(circle_at_top_left,_#123527_0,_#07100d_38%,_#050807_100%)] px-4 py-8 text-zinc-200 sm:px-8">
      <div className="mx-auto max-w-7xl">
        <header className="mb-8 flex flex-col justify-between gap-5 md:flex-row md:items-end">
          <div>
            <div className="mb-3 flex items-center gap-2 text-emerald-300">
              <Droplets size={20} />
              <span className="text-sm font-semibold uppercase tracking-[0.22em]">CrudeTrack</span>
            </div>
            <h1 className="text-4xl font-semibold tracking-tight text-white sm:text-5xl">Brent market outlook</h1>
            <p className="mt-3 max-w-2xl text-zinc-400">
              Historical futures prices and a 30-day machine-learning forecast, refreshed from Yahoo Finance.
            </p>
          </div>
          <ModelSelector value={model} onChange={changeModel} disabled={loading} />
        </header>

        {error && (
          <div className="mb-6 rounded-xl border border-red-400/20 bg-red-400/10 px-4 py-3 text-sm text-red-200">
            {error}
          </div>
        )}

        <section className="grid gap-4 md:grid-cols-3">
          <KPICard label="Current Brent price" value={currentPrice ? `$${Number(currentPrice).toFixed(2)}` : '—'} detail="USD / barrel" />
          <KPICard
            label="30-day predicted change"
            value={predictedChange == null ? '—' : `${predictedChange >= 0 ? '+' : ''}${predictedChange.toFixed(2)}%`}
            detail={model.toUpperCase()}
            tone={predictedChange != null && predictedChange < 0 ? 'amber' : 'emerald'}
          />
          <KPICard
            label="Model RMSE"
            value={modelMetrics[model]?.rmse == null ? '—' : `$${modelMetrics[model].rmse.toFixed(2)}`}
            detail="Test set"
            tone="sky"
          />
        </section>

        <section className="mt-6 grid gap-6 xl:grid-cols-2">
          <article className="rounded-2xl border border-white/10 bg-black/20 p-5 sm:p-6">
            <div className="mb-5 flex items-center justify-between">
              <div>
                <h2 className="text-lg font-semibold text-white">Historical price</h2>
                <p className="text-sm text-zinc-500">Last 90 trading days</p>
              </div>
              <Database className="text-emerald-400" size={20} />
            </div>
            <PriceChart data={recentPrices} />
          </article>

          <article className="rounded-2xl border border-white/10 bg-black/20 p-5 sm:p-6">
            <div className="mb-5 flex items-center justify-between">
              <div>
                <h2 className="text-lg font-semibold text-white">Price forecast</h2>
                <p className="text-sm text-zinc-500">Next 30 trading days · 95% interval</p>
              </div>
              <Activity className="text-amber-400" size={20} />
            </div>
            {loading ? (
              <div className="flex h-[330px] items-center justify-center text-sm text-zinc-500">Running {model.toUpperCase()} forecast…</div>
            ) : (
              <ForecastChart data={forecast} />
            )}
          </article>
        </section>
      </div>
    </main>
  )
}
