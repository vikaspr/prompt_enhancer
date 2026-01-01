import { useState } from 'react'
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/Tabs'

interface PromptPreviewProps {
  systemPrompt: string
  developerPrompt: string
  userPrompt: string
  evaluationPrompt?: string
  metadata: {
    reasoning_strategy: string
    confidence: number
    context_health: number
  }
}

export default function PromptPreview({
  systemPrompt,
  developerPrompt,
  userPrompt,
  evaluationPrompt,
  metadata,
}: PromptPreviewProps) {
  const [activeTab, setActiveTab] = useState('system')

  return (
    <div className="border rounded-lg p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-semibold">Generated Prompts</h2>
        <div className="flex space-x-2 text-sm">
          <span className="px-2 py-1 bg-secondary rounded">
            Strategy: {metadata.reasoning_strategy}
          </span>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="system">System</TabsTrigger>
          <TabsTrigger value="developer">Developer</TabsTrigger>
          <TabsTrigger value="user">User</TabsTrigger>
          {evaluationPrompt && <TabsTrigger value="evaluation">Evaluation</TabsTrigger>}
        </TabsList>

        <TabsContent value="system" className="mt-4">
          <div className="p-4 bg-muted rounded-md">
            <pre className="whitespace-pre-wrap text-sm">{systemPrompt}</pre>
          </div>
        </TabsContent>

        <TabsContent value="developer" className="mt-4">
          <div className="p-4 bg-muted rounded-md">
            <pre className="whitespace-pre-wrap text-sm">{developerPrompt}</pre>
          </div>
        </TabsContent>

        <TabsContent value="user" className="mt-4">
          <div className="p-4 bg-muted rounded-md">
            <pre className="whitespace-pre-wrap text-sm">{userPrompt}</pre>
          </div>
        </TabsContent>

        {evaluationPrompt && (
          <TabsContent value="evaluation" className="mt-4">
            <div className="p-4 bg-muted rounded-md">
              <pre className="whitespace-pre-wrap text-sm">{evaluationPrompt}</pre>
            </div>
          </TabsContent>
        )}
      </Tabs>
    </div>
  )
}

