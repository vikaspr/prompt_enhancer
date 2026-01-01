import { useEffect, useRef } from 'react'
import { Network } from 'vis-network/standalone'

interface GraphVisualizationProps {
  nodes: Array<{
    id: string
    data: any
    labels: string[]
  }>
  edges: Array<{
    id: string
    source: string
    target: string
    type: string
    data: any
  }>
}

export default function GraphVisualization({ nodes, edges }: GraphVisualizationProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const networkRef = useRef<any>(null)

  useEffect(() => {
    if (!containerRef.current || !nodes.length) return

    // Transform data for vis-network
    const visNodes = nodes.map((node) => ({
      id: node.id,
      label: node.data.name || node.id.substring(0, 8),
      title: node.data.description || node.data.name || '',
      color: getNodeColor(node.labels[0] || ''),
      shape: 'dot',
      size: 20,
    }))

    const visEdges = edges.map((edge) => ({
      id: edge.id,
      from: edge.source,
      to: edge.target,
      label: edge.type,
      arrows: 'to',
      color: { color: '#848484' },
    }))

    const data = {
      nodes: visNodes,
      edges: visEdges,
    }

    const options = {
      nodes: {
        shape: 'dot',
        size: 20,
        font: {
          size: 14,
        },
        borderWidth: 2,
      },
      edges: {
        width: 2,
        font: {
          size: 12,
          align: 'middle',
        },
        smooth: {
          type: 'continuous',
        },
      },
      physics: {
        enabled: true,
        stabilization: {
          iterations: 200,
        },
      },
      interaction: {
        hover: true,
        tooltipDelay: 200,
      },
    }

    networkRef.current = new Network(containerRef.current, data, options)

    return () => {
      if (networkRef.current) {
        networkRef.current.destroy()
      }
    }
  }, [nodes, edges])

  const getNodeColor = (label: string): string => {
    const colors: Record<string, string> = {
      Concept: '#4A90E2',
      Task: '#50C878',
      Entity: '#FF6B6B',
      Constraint: '#FFA500',
      DomainKnowledge: '#9B59B6',
      Example: '#1ABC9C',
      OutputRequirement: '#E74C3C',
      EvaluationCriteria: '#3498DB',
    }
    return colors[label] || '#95A5A6'
  }

  return (
    <div className="w-full h-[600px] border rounded-lg">
      <div ref={containerRef} className="w-full h-full" />
    </div>
  )
}

