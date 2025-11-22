import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

const Chatbot = ({ isOpen, onClose, user }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [suggestedActions, setSuggestedActions] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      // Send welcome message when chatbot opens
      addBotMessage("Hello! I'm your crash report system assistant. How can I help you today?", 0.9, [
        'Create new report', 'View reports', 'Check status', 'View statistics'
      ]);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen]);

  const addBotMessage = (content, confidence = 0.0, actions = []) => {
    const newMessage = {
      id: Date.now(),
      type: 'BOT',
      content,
      timestamp: new Date(),
      confidence_score: confidence,
      suggested_actions: actions
    };
    setMessages(prev => [...prev, newMessage]);
    setSuggestedActions(actions);
  };

  const addUserMessage = (content) => {
    const newMessage = {
      id: Date.now(),
      type: 'USER',
      content,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, newMessage]);
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = inputMessage.trim();
    addUserMessage(userMessage);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/api/chatbot/chat/chat/', {
        message: userMessage,
        session_id: sessionId,
        context: { user_role: user?.role || 'USER' }
      }, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      const { response: botResponse, session_id, confidence_score, suggested_actions } = response.data;

      if (session_id) {
        setSessionId(session_id);
      }

      addBotMessage(botResponse, confidence_score, suggested_actions || []);

    } catch (error) {
      console.error('Error sending message:', error);
      addBotMessage(
        "I'm sorry, I encountered an error processing your message. Please try again or contact support if the problem persists.",
        0.0,
        ['Try again', 'Contact support', 'Get help']
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggestedAction = (action) => {
    setInputMessage(action);
    // Auto-send the suggested action
    setTimeout(() => {
      setInputMessage(action);
      sendMessage();
    }, 100);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
    setSessionId(null);
    setSuggestedActions([]);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed bottom-4 right-4 w-96 h-[600px] bg-white rounded-lg shadow-2xl border border-gray-200 flex flex-col z-50">
      {/* Header */}
      <div className="bg-blue-600 text-white p-4 rounded-t-lg flex justify-between items-center">
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></div>
          <h3 className="font-semibold">Crash Report Assistant</h3>
        </div>
        <div className="flex space-x-2">
          <button
            onClick={clearChat}
            className="text-white hover:text-gray-200 text-sm px-2 py-1 rounded"
            title="Clear chat"
          >
            🗑️
          </button>
          <button
            onClick={onClose}
            className="text-white hover:text-gray-200 text-lg font-bold"
            title="Close chat"
          >
            ×
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.type === 'USER' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${message.type === 'USER'
                  ? 'bg-blue-600 text-white'
                  : 'bg-white text-gray-800 border border-gray-200'
                }`}
            >
              <div className="text-sm">{message.content}</div>
              {message.type === 'BOT' && message.confidence_score > 0 && (
                <div className="text-xs text-gray-500 mt-1">
                  Confidence: {Math.round(message.confidence_score * 100)}%
                </div>
              )}
              <div className="text-xs text-gray-400 mt-1">
                {message.timestamp.toLocaleTimeString()}
              </div>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-lg px-4 py-2">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Actions */}
      {suggestedActions.length > 0 && (
        <div className="px-4 py-2 bg-gray-100 border-t border-gray-200">
          <div className="text-xs text-gray-600 mb-2">Suggested actions:</div>
          <div className="flex flex-wrap gap-2">
            {suggestedActions.map((action, index) => (
              <button
                key={index}
                onClick={() => handleSuggestedAction(action)}
                className="bg-blue-100 hover:bg-blue-200 text-blue-800 text-xs px-3 py-1 rounded-full border border-blue-200 transition-colors"
              >
                {action}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-gray-200 bg-white">
        <div className="flex space-x-2">
          <textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask me anything about crash reports..."
            className="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows="2"
            disabled={isLoading}
          />
          <button
            onClick={sendMessage}
            disabled={!inputMessage.trim() || isLoading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white px-4 py-2 rounded-lg transition-colors disabled:cursor-not-allowed"
          >
            {isLoading ? '⏳' : '📤'}
          </button>
        </div>
        <div className="text-xs text-gray-500 mt-2">
          Press Enter to send, Shift+Enter for new line
        </div>
      </div>
    </div>
  );
};

export default Chatbot;
