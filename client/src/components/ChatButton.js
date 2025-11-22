import React from 'react';

const ChatButton = ({ onClick, isOpen }) => {
  return (
    <button
      onClick={onClick}
      className={`fixed bottom-6 right-6 w-16 h-16 rounded-full shadow-lg transition-all duration-300 transform hover:scale-110 z-40 ${
        isOpen 
          ? 'bg-red-500 hover:bg-red-600' 
          : 'bg-blue-600 hover:bg-blue-700'
      }`}
      title={isOpen ? 'Close chat' : 'Open chat'}
    >
      <div className="flex items-center justify-center text-white text-2xl">
        {isOpen ? '×' : '💬'}
      </div>
      
      {/* Pulse animation when not open */}
      {!isOpen && (
        <div className="absolute inset-0 rounded-full bg-blue-400 animate-ping opacity-75"></div>
      )}
      
      {/* Notification badge */}
      <div className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full flex items-center justify-center">
        <span className="text-white text-xs">!</span>
      </div>
    </button>
  );
};

export default ChatButton;
