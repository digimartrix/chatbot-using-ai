# -*- coding: utf-8 -*-
"""
Simple AI Chat Program using Groq API
"""

import sys
import io

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='replace')

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from openai import OpenAI

def main():
    print("=" * 50)
    print("  Simple AI Chat (Powered by Groq + Llama)")
    print("=" * 50)
    print()
    
    # Groq API (gsk_ keys are for Groq)
    client = OpenAI(
        api_key=os.environ.get("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1"
    )
    
    print("Connected! Type your message and press Enter.")
    print("Type 'quit' to exit.")
    print("-" * 50)
    
    messages = []
    
    while True:
        user_input = input("\nYou: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        try:
            messages.append({"role": "user", "content": user_input})
            
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages
            )
            
            ai_response = response.choices[0].message.content
            messages.append({"role": "assistant", "content": ai_response})
            
            print(f"\nAI: {ai_response}")
            
        except Exception as e:
            print(f"\nError: {e}")
            if messages and messages[-1]["role"] == "user":
                messages.pop()

if __name__ == "__main__":
    main()
