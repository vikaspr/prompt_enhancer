import { useState } from 'react'
import { PromptRequest } from '../services/api'
import { Send, FileText } from 'lucide-react'

interface PromptInputProps {
  onGenerate: (request: PromptRequest) => void
  isLoading: boolean
}

export default function PromptInput({ onGenerate, isLoading }: PromptInputProps) {
  const [userInput, setUserInput] = useState('')
  const [targetLLM, setTargetLLM] = useState('GPT-4')
  const [outputFormat, setOutputFormat] = useState('text')
  const [tone, setTone] = useState('technical')
  const [tokenLimit, setTokenLimit] = useState<number | undefined>()
  const [includeEvaluation, setIncludeEvaluation] = useState(false)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    const request: PromptRequest = {
      user_input: userInput,
      constraints: {
        target_llm: targetLLM,
        output_format: outputFormat,
        tone: tone,
        token_limit: tokenLimit,
        include_evaluation: includeEvaluation,
      },
    }

    onGenerate(request)
  }

  return (
    <div className="border rounded-lg p-6 space-y-4">
      <h2 className="text-2xl font-semibold">Input</h2>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-2">
            Your Prompt
          </label>
          <textarea
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            placeholder="Enter your prompt or task description..."
            className="w-full min-h-[200px] p-3 border rounded-md resize-y"
            required
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">
              Target LLM
            </label>
            <select
              value={targetLLM}
              onChange={(e) => setTargetLLM(e.target.value)}
              className="w-full p-2 border rounded-md"
            >
              <option value="GPT-4">GPT-4</option>
              <option value="GPT-3.5">GPT-3.5</option>
              <option value="Claude-3">Claude-3</option>
              <option value="Claude-2">Claude-2</option>
              <option value="Gemini">Gemini</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Output Format
            </label>
            <select
              value={outputFormat}
              onChange={(e) => setOutputFormat(e.target.value)}
              className="w-full p-2 border rounded-md"
            >
              <option value="text">Text</option>
              <option value="JSON">JSON</option>
              <option value="code">Code</option>
              <option value="markdown">Markdown</option>
              <option value="explanation">Explanation</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Tone
            </label>
            <select
              value={tone}
              onChange={(e) => setTone(e.target.value)}
              className="w-full p-2 border rounded-md"
            >
              <option value="technical">Technical</option>
              <option value="conversational">Conversational</option>
              <option value="concise">Concise</option>
              <option value="verbose">Verbose</option>
              <option value="formal">Formal</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Token Limit (optional)
            </label>
            <input
              type="number"
              value={tokenLimit || ''}
              onChange={(e) => setTokenLimit(e.target.value ? parseInt(e.target.value) : undefined)}
              placeholder="e.g., 4000"
              className="w-full p-2 border rounded-md"
              min="100"
            />
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <input
            type="checkbox"
            id="includeEvaluation"
            checked={includeEvaluation}
            onChange={(e) => setIncludeEvaluation(e.target.checked)}
            className="rounded"
          />
          <label htmlFor="includeEvaluation" className="text-sm">
            Include evaluation prompt
          </label>
        </div>

        <button
          type="submit"
          disabled={isLoading || !userInput.trim()}
          className="w-full flex items-center justify-center space-x-2 px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Send className="h-4 w-4" />
          <span>{isLoading ? 'Generating...' : 'Generate Enhanced Prompt'}</span>
        </button>
      </form>
    </div>
  )
}

