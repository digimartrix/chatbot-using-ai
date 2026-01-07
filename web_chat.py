"""
Web-based AI Chat using Flask + Groq API
Access at: http://localhost:5001
"""

from flask import Flask, render_template_string, request, jsonify
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Groq API client
client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# Chat history
messages = []

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Assistant</title>
    <!-- Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
    <!-- Markdown & Highlight -->
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
    
    <style>
        :root {
            --bg-color: #0B0F19;
            --sidebar-bg: rgba(20, 24, 35, 0.6);
            --glass-bg: rgba(255, 255, 255, 0.05);
            --glass-border: rgba(255, 255, 255, 0.08);
            --accent-gradient: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
            --text-primary: #F3F4F6;
            --text-secondary: #9CA3AF;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-color);
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(99, 102, 241, 0.1) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(168, 85, 247, 0.1) 0%, transparent 40%);
            color: var(--text-primary);
            display: flex;
            height: 100vh;
            overflow: hidden;
        }

        /* Sidebar */
        .sidebar {
            width: 280px;
            background: var(--sidebar-bg);
            backdrop-filter: blur(20px);
            border-right: 1px solid var(--glass-border);
            display: flex;
            flex-direction: column;
            padding: 24px;
            transition: transform 0.3s ease;
            z-index: 10;
        }
        
        .logo {
            font-weight: 600;
            font-size: 20px;
            margin-bottom: 32px;
            background: var(--accent-gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .new-chat-btn {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            padding: 14px;
            border: none;
            border-radius: 12px;
            background: var(--accent-gradient);
            color: white;
            cursor: pointer;
            transition: opacity 0.2s, transform 0.2s;
            font-size: 14px;
            font-weight: 500;
            box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3);
        }

        .new-chat-btn:hover {
            opacity: 0.9;
            transform: translateY(-1px);
        }

        .history-section {
            margin-top: 30px;
        }
        
        .history-label {
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--text-secondary);
            margin-bottom: 12px;
        }

        /* Main Chat Area */
        .main-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            position: relative;
        }

        .chat-container {
            flex: 1;
            overflow-y: auto;
            scroll-behavior: smooth;
            padding: 40px;
            padding-bottom: 140px; /* Space for input */
            display: flex;
            flex-direction: column;
            gap: 24px;
        }
        
        /* Scrollbar */
        .chat-container::-webkit-scrollbar { width: 6px; }
        .chat-container::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 3px; }

        .welcome-screen {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -60%);
            text-align: center;
            opacity: 1;
            transition: opacity 0.5s;
        }

        .welcome-screen h1 {
            font-size: 42px;
            font-weight: 600;
            margin-bottom: 16px;
            background: linear-gradient(to right, #fff, #9ca3af);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .welcome-screen p { color: var(--text-secondary); }

        /* Messages */
        .message-row {
            display: flex;
            width: 100%;
            max-width: 900px;
            margin: 0 auto;
            opacity: 0;
            animation: slideUp 0.4s forwards;
        }
        
        @keyframes slideUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .message-row.user-row {
            justify-content: flex-end;
        }

        .message-bubble {
            padding: 16px 24px;
            border-radius: 18px;
            font-size: 15px;
            line-height: 1.6;
            max-width: 85%;
            position: relative;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .user-bubble {
            background: var(--accent-gradient);
            color: white;
            border-bottom-right-radius: 4px;
        }

        .ai-bubble {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            color: var(--text-primary);
            border-bottom-left-radius: 4px;
            backdrop-filter: blur(10px);
            width: 100%;
        }

        /* Markdown Styles */
        .markdown-content p { margin-bottom: 16px; }
        .markdown-content p:last-child { margin-bottom: 0; }
        .markdown-content h1, .markdown-content h2, .markdown-content h3 { margin-top: 24px; margin-bottom: 16px; font-weight: 600; color: white; }
        .markdown-content ul, .markdown-content ol { margin-left: 24px; margin-bottom: 16px; }
        .markdown-content li { margin-bottom: 8px; }
        .markdown-content code { background: rgba(0,0,0,0.3); padding: 2px 6px; border-radius: 4px; font-family: 'Consolas', 'Monaco', monospace; font-size: 14px; color: #e2e8f0; }
        .markdown-content pre { background: #1e1e1e !important; padding: 16px; border-radius: 8px; overflow-x: auto; margin-bottom: 16px; border: 1px solid var(--glass-border); }
        .markdown-content pre code { background: transparent; padding: 0; color: inherit; }
        .markdown-content strong { color: white; font-weight: 600; }
        .markdown-content blockquote { border-left: 4px solid #6366f1; padding-left: 16px; margin: 16px 0; color: var(--text-secondary); }
        .markdown-content a { color: #818cf8; text-decoration: none; }
        .markdown-content a:hover { text-decoration: underline; }

        /* Input Area - Floating */
        .input-container {
            position: absolute;
            bottom: 24px;
            left: 50%;
            transform: translateX(-50%);
            width: 90%;
            max-width: 800px;
            z-index: 20;
        }

        .input-box-wrapper {
            background: rgba(30, 35, 50, 0.7);
            backdrop-filter: blur(20px);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            padding: 12px 16px; 
            display: flex;
            align-items: flex-end;
            box-shadow: 0 8px 32px rgba(0,0,0,0.2);
            transition: box-shadow 0.3s, border-color 0.3s;
        }

        .input-box-wrapper:focus-within {
            border-color: rgba(168, 85, 247, 0.5);
            box-shadow: 0 8px 40px rgba(99, 102, 241, 0.15);
        }

        textarea {
            flex: 1;
            background: transparent;
            border: none;
            color: white;
            font-size: 16px;
            resize: none;
            outline: none;
            font-family: inherit;
            line-height: 1.5;
            padding: 8px;
            max-height: 200px;
            height: 40px; /* Init height */
        }
        
        textarea::placeholder { color: var(--text-secondary); }

        .send-btn {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            cursor: pointer;
            width: 40px;
            height: 40px;
            border-radius: 12px;
            color: var(--text-secondary);
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 2px;
        }
        
        .send-btn.active {
            background: var(--accent-gradient);
            color: white;
            border: none;
        }

        .send-btn:hover { transform: scale(1.05); }

        /* Loading */
        .typing-indicator {
            display: flex;
            gap: 4px;
            padding: 4px;
        }
        .dot {
            width: 6px;
            height: 6px;
            background: var(--text-secondary);
            border-radius: 50%;
            animation: bounce 1.4s infinite ease-in-out both;
        }
        .dot:nth-child(1) { animation-delay: -0.32s; }
        .dot:nth-child(2) { animation-delay: -0.16s; }
        
        @keyframes bounce {
            0%, 80%, 100% { transform: scale(0); }
            40% { transform: scale(1); }
        }

        /* Responsive */
        @media (max-width: 768px) {
            .sidebar { 
                position: absolute;
                transform: translateX(-100%);
                height: 100%;
                box-shadow: 10px 0 30px rgba(0,0,0,0.5);
            }
            .sidebar.open { transform: translateX(0); }
        }

    </style>
</head>
<body>

    <!-- Sidebar -->
    <div class="sidebar">
        <div class="logo">
            <svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 24 24" height="24" width="24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"></path></svg>
            AI Assistant
        </div>
        <button class="new-chat-btn" onclick="location.reload()">
            <svg stroke="currentColor" fill="none" stroke-width="2" viewBox="0 0 24 24" height="18" width="18"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
            New Chat
        </button>
        <div class="history-section">
            <div class="history-label">Recent</div>
            <!-- History items would adhere -->
        </div>
    </div>

    <!-- Main Chat -->
    <div class="main-content">
        
        <!-- Welcome Hero -->
        <div class="welcome-screen" id="welcome-screen">
            <h1>Hello, Friend</h1>
            <p>How can I help you today?</p>
        </div>

        <div class="chat-container" id="chat-container">
            <!-- Messages -->
        </div>

        <div class="input-container">
            <div class="input-box-wrapper">
                <textarea id="user-input" rows="1" placeholder="Message AI Assistant..."></textarea>
                <button id="send-btn" class="send-btn">
                    <svg stroke="currentColor" fill="none" stroke-width="2" viewBox="0 0 24 24" height="20" width="20"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>
                </button>
            </div>
        </div>
    </div>

    <script>
        // Configure Marked
        marked.setOptions({
            highlight: function(code, lang) {
                const language = highlight.getLanguage(lang) ? lang : 'plaintext';
                return highlight.highlight(code, { language }).value;
            },
            langPrefix: 'hljs language-',
            breaks: true
        });

        const chatContainer = document.getElementById('chat-container');
        const userInput = document.getElementById('user-input');
        const sendBtn = document.getElementById('send-btn');
        const welcomeScreen = document.getElementById('welcome-screen');

        // Auto-resize textarea
        userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 200) + 'px';
            if(this.value.trim().length > 0) {
                sendBtn.classList.add('active');
            } else {
                sendBtn.classList.remove('active');
            }
        });

        function addMessage(text, sender) {
            // Hide welcome screen on first message
            welcomeScreen.style.opacity = '0';
            setTimeout(() => welcomeScreen.style.display = 'none', 500);

            const isAi = sender === 'ai';
            const row = document.createElement('div');
            row.className = `message-row ${isAi ? 'ai-row' : 'user-row'}`;
            
            // For AI, we render Markdown. For User, plain text (safely).
            let contentHtml = '';
            if (isAi && text) {
                contentHtml = marked.parse(text);
            } else {
                contentHtml = text.replace(/</g, "&lt;").replace(/>/g, "&gt;"); // Simple escape
            }

            row.innerHTML = `
                <div class="message-bubble ${isAi ? 'ai-bubble' : 'user-bubble'}">
                    <div class="message-text ${isAi ? 'markdown-content' : ''}">${contentHtml}</div>
                </div>
            `;
            
            chatContainer.appendChild(row);
            chatContainer.scrollTop = chatContainer.scrollHeight;
            return row.querySelector('.message-text');
        }
        
        function addLoadingIndicator() {
            const row = document.createElement('div');
            row.className = 'message-row ai-row';
            row.id = 'loading-row';
            row.innerHTML = `
                 <div class="message-bubble ai-bubble">
                    <div class="typing-indicator">
                        <div class="dot"></div>
                        <div class="dot"></div>
                        <div class="dot"></div>
                    </div>
                </div>
            `;
            chatContainer.appendChild(row);
            chatContainer.scrollTop = chatContainer.scrollHeight;
            return row;
        }

        async function sendMessage() {
            const text = userInput.value.trim();
            if (!text) return;

            addMessage(text, 'user');
            
            userInput.value = '';
            userInput.style.height = '40px';
            sendBtn.classList.remove('active');

            const loadingRow = addLoadingIndicator();

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: text })
                });
                
                const data = await response.json();
                
                // Remove loading
                loadingRow.remove();
                
                // Add AI response
                addMessage(data.response, 'ai');

            } catch (error) {
                loadingRow.remove();
                addMessage('Error: ' + error.message, 'ai');
            }
        }

        sendBtn.onclick = sendMessage;
        
        userInput.onkeydown = (e) => { 
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        };
    </script>
</body>
</html>
'''

# System prompt for better response quality
SYSTEM_PROMPT = {
    "role": "system",
    "content": "You are a helpful, professional, and intelligent AI assistant. Your interface supports Markdown rendering. Always use Markdown for your responses: use **bold** for emphasis, lists for structured data, and code blocks for code. Keep your responses concise, well-formatted, and visually appealing. Avoid long walls of text."
}

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    global messages
    user_message = request.json.get('message', '')
    
    if not user_message:
        return jsonify({"response": ""})

    # Initialize with system prompt if empty
    if not messages:
        messages.append(SYSTEM_PROMPT)

    messages.append({"role": "user", "content": user_message})
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )
        ai_response = response.choices[0].message.content
        messages.append({"role": "assistant", "content": ai_response})
        return jsonify({"response": ai_response})
    except Exception as e:
        return jsonify({"response": f"Error: {str(e)}"})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("  AI CHAT WEB APP - Modern Premium")
    print("="*50)
    print("\n  Open this link in your browser:")
    print("\n  >>> http://localhost:5001 <<<")
    print("\n  Press Ctrl+C to stop the server")
    print("="*50 + "\n")
    app.run(debug=False, port=5001)

