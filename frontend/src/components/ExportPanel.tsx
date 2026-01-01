import { useState } from 'react'
import { Copy, Check, ExternalLink } from 'lucide-react'
import { PromptResponse } from '../services/api'

interface ExportPanelProps {
  prompts: PromptResponse
  sessionId: string | null
}

export default function ExportPanel({ prompts, sessionId }: ExportPanelProps) {
  const [copied, setCopied] = useState<string | null>(null)

  const copyToClipboard = (text: string, type: string) => {
    navigator.clipboard.writeText(text)
    setCopied(type)
    setTimeout(() => setCopied(null), 2000)
  }

  const exportToChatGPT = () => {
    const fullPrompt = `${prompts.system_prompt}\n\n${prompts.user_prompt}`
    const url = `https://chat.openai.com/?q=${encodeURIComponent(fullPrompt)}`
    window.open(url, '_blank')
  }

  const exportToClaude = () => {
    const fullPrompt = `${prompts.system_prompt}\n\n${prompts.user_prompt}`
    const url = `https://claude.ai/new?prompt=${encodeURIComponent(fullPrompt)}`
    window.open(url, '_blank')
  }

  return (
    <div className="border rounded-lg p-6 space-y-4">
      <h2 className="text-2xl font-semibold">Export</h2>
      
      <div className="space-y-2">
        <button
          onClick={() => copyToClipboard(prompts.system_prompt, 'system')}
          className="w-full flex items-center justify-between p-3 border rounded-md hover:bg-accent"
        >
          <span>Copy System Prompt</span>
          {copied === 'system' ? (
            <Check className="h-4 w-4 text-green-600" />
          ) : (
            <Copy className="h-4 w-4" />
          )}
        </button>

        <button
          onClick={() => copyToClipboard(prompts.developer_prompt, 'developer')}
          className="w-full flex items-center justify-between p-3 border rounded-md hover:bg-accent"
        >
          <span>Copy Developer Prompt</span>
          {copied === 'developer' ? (
            <Check className="h-4 w-4 text-green-600" />
          ) : (
            <Copy className="h-4 w-4" />
          )}
        </button>

        <button
          onClick={() => copyToClipboard(prompts.user_prompt, 'user')}
          className="w-full flex items-center justify-between p-3 border rounded-md hover:bg-accent"
        >
          <span>Copy User Prompt</span>
          {copied === 'user' ? (
            <Check className="h-4 w-4 text-green-600" />
          ) : (
            <Copy className="h-4 w-4" />
          )}
        </button>

        <div className="pt-2 border-t">
          <p className="text-sm font-medium mb-2">Export to LLM:</p>
          <div className="space-y-2">
            <button
              onClick={exportToChatGPT}
              className="w-full flex items-center justify-center space-x-2 p-3 border rounded-md hover:bg-accent"
            >
              <ExternalLink className="h-4 w-4" />
              <span>Open in ChatGPT</span>
            </button>
            <button
              onClick={exportToClaude}
              className="w-full flex items-center justify-center space-x-2 p-3 border rounded-md hover:bg-accent"
            >
              <ExternalLink className="h-4 w-4" />
              <span>Open in Claude</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

