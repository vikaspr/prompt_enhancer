import { useQuery } from '@tanstack/react-query'
import { graphApi } from '../services/api'
import GraphVisualization from '../components/GraphVisualization'
import { Loader2 } from 'lucide-react'

export default function GraphViewPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['graph-structure'],
    queryFn: () => graphApi.getStructure(),
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center p-8">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
        <span className="ml-2">Loading graph...</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-4 border border-destructive rounded-lg bg-destructive/10">
        <p className="text-destructive">
          Error loading graph: {error instanceof Error ? error.message : 'Unknown error'}
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-4xl font-bold mb-2">Graph Visualization</h1>
        <p className="text-muted-foreground">
          Interactive visualization of the semantic graph
        </p>
      </div>

      {data && (
        <div className="border rounded-lg p-4">
          <GraphVisualization
            nodes={data.nodes}
            edges={data.edges}
          />
        </div>
      )}
    </div>
  )
}

