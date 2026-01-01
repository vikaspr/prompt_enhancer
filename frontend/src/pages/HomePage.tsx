import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { promptApi, PromptRequest } from '../services/api'
import PromptInput from '../components/PromptInput'
import PromptPreview from '../components/PromptPreview'
import ContextHealth from '../components/ContextHealth'
import ExportPanel from '../components/ExportPanel'
import { Loader2 } from 'lucide-react'

export default function HomePage() {
  const [sessionId, setSessionId] = useState<string | null>(null)
  
  const mutation = useMutation({
    mutationFn: (request: PromptRequest) => promptApi.generate(request),
    onSuccess: (data) => {
      // Store session ID for later use
      if (data.metadata) {
        // Session ID would come from the response or we generate it
        setSessionId(crypto.randomUUID())
      }
    },
  })

  const handleGenerate = (request: PromptRequest) => {
    mutation.mutate(request)
  }

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h1 className="text-4xl font-bold mb-2">Graph-Based Prompt Enhancer</h1>
        <p className="text-muted-foreground">
          Transform your prompts with semantic graph reasoning
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <PromptInput onGenerate={handleGenerate} isLoading={mutation.isPending} />
          
          {mutation.data && (
            <ContextHealth
              health={mutation.data.metadata.context_health}
              confidence={mutation.data.metadata.confidence}
              nodeCount={mutation.data.metadata.graph_node_count || 0}
              edgeCount={mutation.data.metadata.graph_edge_count || 0}
            />
          )}
        </div>

        <div className="space-y-4">
          {mutation.isPending && (
            <div className="flex items-center justify-center p-8 border rounded-lg">
              <Loader2 className="h-8 w-8 animate-spin text-primary" />
              <span className="ml-2">Generating enhanced prompts...</span>
            </div>
          )}

          {mutation.data && (
            <>
              <PromptPreview
                systemPrompt={mutation.data.system_prompt}
                developerPrompt={mutation.data.developer_prompt}
                userPrompt={mutation.data.user_prompt}
                evaluationPrompt={mutation.data.evaluation_prompt}
                metadata={mutation.data.metadata}
              />
              <ExportPanel
                prompts={mutation.data}
                sessionId={sessionId}
              />
            </>
          )}

          {mutation.isError && (
            <div className="p-4 border border-destructive rounded-lg bg-destructive/10">
              <p className="text-destructive">
                Error: {mutation.error instanceof Error ? mutation.error.message : 'Unknown error'}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

