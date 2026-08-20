import React, { useState } from 'react';
import AdminLayout from '../../components/admin/AdminLayout';
import { MessageSquare, Send, Sparkles } from 'lucide-react';
import api from '../../services/api';
import { AICommandResponse } from '../../types';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  confirmationData?: any;
}

const AIAssistant: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [pendingConfirmation, setPendingConfirmation] = useState<any>(null);

  const examplePrompts = [
    "Move Rahul to B-05",
    "Assign Priya to C-12",
    "Where is Rahul sitting?",
    "Show available seats on floor 1",
    "Unassign Rahul"
  ];

  const handleSendMessage = async (message?: string) => {
    const prompt = message || input;
    if (!prompt.trim() || loading) return;

    const userMessage: Message = { role: 'user', content: prompt };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await api.post<AICommandResponse>('/api/ai/command', { prompt });
      const data = response.data;

      // Log response for debugging (safe - no secrets)
      console.log('[AI Assistant] Response:', {
        success: data.success,
        message: data.message?.substring(0, 100),
        requires_confirmation: data.requires_confirmation,
        has_data: !!data.data,
        has_confirmation_data: !!data.confirmation_data
      });

      const assistantMessage: Message = {
        role: 'assistant',
        content: data.message,
        confirmationData: data.requires_confirmation ? data.confirmation_data : undefined
      };

      setMessages(prev => [...prev, assistantMessage]);

      if (data.requires_confirmation && data.confirmation_data) {
        setPendingConfirmation(data.confirmation_data);
      } else {
        setPendingConfirmation(null);
      }
    } catch (error: any) {
      console.error('[AI Assistant] Error:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: error.response?.data?.detail || 'Sorry, I encountered an error processing your request.'
      };
      setMessages(prev => [...prev, errorMessage]);
      setPendingConfirmation(null);
    } finally {
      setLoading(false);
    }
  };

  const handleConfirm = async () => {
    if (!pendingConfirmation) return;

    setLoading(true);
    
    const confirmMessage: Message = { role: 'user', content: '[Confirmed]' };
    setMessages(prev => [...prev, confirmMessage]);

    try {
      const response = await api.post<AICommandResponse>('/api/ai/confirm', {
        intent: pendingConfirmation
      });

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.data.message
      };

      setMessages(prev => [...prev, assistantMessage]);
      setPendingConfirmation(null);
    } catch (error: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: error.response?.data?.detail || 'Failed to execute command.'
      };
      setMessages(prev => [...prev, errorMessage]);
      setPendingConfirmation(null);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    setPendingConfirmation(null);
    const cancelMessage: Message = {
      role: 'assistant',
      content: 'Operation cancelled. How else can I help you?'
    };
    setMessages(prev => [...prev, cancelMessage]);
  };

  return (
    <AdminLayout>
      <div className="p-6 h-full flex flex-col">
        {/* Header */}
        <div className="mb-6">
          <div className="flex items-center mb-2">
            <MessageSquare className="w-7 h-7 text-blue-600 mr-3" />
            <h1 className="text-2xl font-bold text-slate-900">AI Seating Assistant</h1>
          </div>
          <p className="text-slate-600">Manage office seating using natural language commands</p>
        </div>

        {/* Main Content */}
        <div className="flex-1 flex gap-6 min-h-0">
          {/* Chat Area */}
          <div className="flex-1 bg-white rounded-lg border border-slate-200 flex flex-col">
            {/* Messages */}
            <div className="flex-1 p-6 overflow-y-auto">
              {messages.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-center">
                  <div className="w-16 h-16 bg-blue-50 rounded-full flex items-center justify-center mb-4">
                    <Sparkles className="w-8 h-8 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-slate-900 mb-2">AI Seating Assistant</h3>
                  <p className="text-slate-600 max-w-md">
                    Use natural language to manage employee seating. Ask about seat availability, move employees, or assign seats.
                  </p>
                </div>
              ) : (
                <div className="space-y-4">
                  {messages.map((message, index) => (
                    <div key={index} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                      <div className={`max-w-xl rounded-lg px-4 py-3 ${
                        message.role === 'user'
                          ? 'bg-blue-600 text-white'
                          : 'bg-slate-100 text-slate-900'
                      }`}>
                        <p className="text-sm whitespace-pre-wrap">{message.content}</p>
                        
                        {message.confirmationData && (
                          <div className="mt-3 pt-3 border-t border-slate-300">
                            <div className="space-y-2 mb-3">
                              <div className="flex justify-between text-xs">
                                <span className="font-medium">Employee:</span>
                                <span>{message.confirmationData.employee_name}</span>
                              </div>
                              {message.confirmationData.current_seat && (
                                <div className="flex justify-between text-xs">
                                  <span className="font-medium">Current Seat:</span>
                                  <span>{message.confirmationData.current_seat}</span>
                                </div>
                              )}
                              {message.confirmationData.target_seat && (
                                <div className="flex justify-between text-xs">
                                  <span className="font-medium">New Seat:</span>
                                  <span>{message.confirmationData.target_seat}</span>
                                </div>
                              )}
                            </div>
                            {index === messages.length - 1 && (
                              <div className="flex gap-2">
                                <button
                                  onClick={handleConfirm}
                                  disabled={loading}
                                  className="flex-1 bg-green-600 hover:bg-green-700 text-white text-xs font-medium py-2 px-3 rounded transition disabled:opacity-50"
                                >
                                  Confirm
                                </button>
                                <button
                                  onClick={handleCancel}
                                  disabled={loading}
                                  className="flex-1 bg-slate-600 hover:bg-slate-700 text-white text-xs font-medium py-2 px-3 rounded transition disabled:opacity-50"
                                >
                                  Cancel
                                </button>
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                  {loading && (
                    <div className="flex justify-start">
                      <div className="bg-slate-100 rounded-lg px-4 py-3">
                        <div className="flex space-x-2">
                          <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                          <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Input */}
            <div className="border-t border-slate-200 p-4">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                  placeholder="Type a command..."
                  className="flex-1 px-4 py-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                  disabled={loading}
                />
                <button
                  onClick={() => handleSendMessage()}
                  disabled={loading || !input.trim()}
                  className="px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
            </div>
          </div>

          {/* Example Prompts Sidebar */}
          <div className="w-80 bg-white rounded-lg border border-slate-200 p-5">
            <h3 className="text-sm font-semibold text-slate-900 mb-4">Example Commands</h3>
            <div className="space-y-2">
              {examplePrompts.map((prompt, index) => (
                <button
                  key={index}
                  onClick={() => handleSendMessage(prompt)}
                  disabled={loading}
                  className="w-full text-left px-3 py-2.5 text-sm text-slate-700 bg-slate-50 hover:bg-slate-100 rounded-lg transition disabled:opacity-50"
                >
                  {prompt}
                </button>
              ))}
            </div>

            <div className="mt-6 p-4 bg-blue-50 border border-blue-100 rounded-lg">
              <h4 className="text-xs font-semibold text-blue-900 mb-2">Quick Tips</h4>
              <ul className="text-xs text-blue-700 space-y-1.5">
                <li>• Use natural language to describe actions</li>
                <li>• Specify employee names and seat numbers</li>
                <li>• Ask about availability by floor or zone</li>
                <li>• Confirmation required for changes</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </AdminLayout>
  );
};

export default AIAssistant;
