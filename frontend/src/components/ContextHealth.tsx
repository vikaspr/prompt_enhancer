import { Activity, TrendingUp, Network } from 'lucide-react'

interface ContextHealthProps {
  health: number
  confidence: number
  nodeCount: number
  edgeCount: number
}

export default function ContextHealth({
  health,
  confidence,
  nodeCount,
  edgeCount,
}: ContextHealthProps) {
  const getHealthColor = (value: number) => {
    if (value >= 0.8) return 'text-green-600'
    if (value >= 0.6) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getHealthLabel = (value: number) => {
    if (value >= 0.8) return 'Excellent'
    if (value >= 0.6) return 'Good'
    return 'Needs Improvement'
  }

  return (
    <div className="border rounded-lg p-6 space-y-4">
      <h2 className="text-2xl font-semibold">Context Health</h2>
      
      <div className="space-y-3">
        <div>
          <div className="flex items-center justify-between mb-1">
            <span className="text-sm font-medium">Overall Health</span>
            <span className={`text-sm font-bold ${getHealthColor(health)}`}>
              {getHealthLabel(health)}
            </span>
          </div>
          <div className="w-full bg-secondary rounded-full h-2">
            <div
              className={`h-2 rounded-full ${
                health >= 0.8 ? 'bg-green-600' : health >= 0.6 ? 'bg-yellow-600' : 'bg-red-600'
              }`}
              style={{ width: `${health * 100}%` }}
            />
          </div>
          <span className="text-xs text-muted-foreground">
            {(health * 100).toFixed(1)}%
          </span>
        </div>

        <div>
          <div className="flex items-center justify-between mb-1">
            <span className="text-sm font-medium">Confidence</span>
            <span className="text-sm font-bold">{confidence.toFixed(2)}</span>
          </div>
          <div className="w-full bg-secondary rounded-full h-2">
            <div
              className="h-2 rounded-full bg-primary"
              style={{ width: `${confidence * 100}%` }}
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 pt-2">
          <div className="flex items-center space-x-2">
            <Network className="h-4 w-4 text-muted-foreground" />
            <div>
              <p className="text-sm font-medium">{nodeCount}</p>
              <p className="text-xs text-muted-foreground">Nodes</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Activity className="h-4 w-4 text-muted-foreground" />
            <div>
              <p className="text-sm font-medium">{edgeCount}</p>
              <p className="text-xs text-muted-foreground">Edges</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

