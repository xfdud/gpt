#!/usr/bin/env python3
"""
ChatGPT CLI Client - Secure Cross-Platform Implementation
Author: Your Name
Description: Command-line interface for ChatGPT API
Compatible with: Windows CMD, PowerShell, Linux, Termux, macOS

Usage:
    python chatgpt_cli.py "Your question here"
    python chatgpt_cli.py -i  (interactive mode)
    python chatgpt_cli.py -h  (help)

Setup:
    1. Set environment variable with your API key:
       Linux/Mac/Termux: export OPENAI_API_KEY='your-key'
       Windows CMD: set OPENAI_API_KEY=your-key
       Windows PowerShell: $env:OPENAI_API_KEY='your-key'
    
    2. Run: python chatgpt_cli.py "Your question"
"""

import os
import sys
import json
import platform
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from datetime import datetime

# Configuration
API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-3.5-turbo"
DEFAULT_TEMPERATURE = 0.7
MAX_TOKENS = 2000

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    
    @staticmethod
    def disable():
        """Disable colors for Windows CMD compatibility"""
        Colors.HEADER = ''
        Colors.BLUE = ''
        Colors.CYAN = ''
        Colors.GREEN = ''
        Colors.YELLOW = ''
        Colors.RED = ''
        Colors.BOLD = ''
        Colors.UNDERLINE = ''
        Colors.END = ''

# Disable colors on Windows CMD
if platform.system() == 'Windows' and 'ANSICON' not in os.environ:
    Colors.disable()

def print_header():
    """Print application header"""
    print(f"\n{Colors.CYAN}{'=' * 60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}ChatGPT CLI Client{Colors.END}")
    print(f"{Colors.CYAN}{'=' * 60}{Colors.END}\n")

def print_error(message):
    """Print error message"""
    print(f"{Colors.RED}❌ Error: {message}{Colors.END}")

def print_success(message):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")

def print_info(message):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {message}{Colors.END}")

def get_api_key():
    """Retrieve API key from environment variable"""
    api_key = os.environ.get('OPENAI_API_KEY')
    
    if not api_key:
        print_error("OPENAI_API_KEY environment variable not set!")
        print("\n" + Colors.YELLOW + "Setup Instructions:" + Colors.END)
        print("  Linux/Mac/Termux:")
        print("    export OPENAI_API_KEY='your-key-here'")
        print("    echo 'export OPENAI_API_KEY=\"your-key\"' >> ~/.bashrc")
        print("\n  Windows CMD:")
        print("    set OPENAI_API_KEY=your-key-here")
        print("    setx OPENAI_API_KEY \"your-key-here\"  (permanent)")
        print("\n  Windows PowerShell:")
        print("    $env:OPENAI_API_KEY='your-key-here'")
        print("    [Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key', 'User')")
        sys.exit(1)
    
    return api_key

def chat_with_gpt(prompt, api_key, model=DEFAULT_MODEL, temperature=DEFAULT_TEMPERATURE):
    """
    Send request to ChatGPT API and return response
    
    Args:
        prompt (str): User's question/prompt
        api_key (str): OpenAI API key
        model (str): Model to use (default: gpt-3.5-turbo)
        temperature (float): Response creativity (0-1)
    
    Returns:
        str: ChatGPT's response or error message
    """
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": MAX_TOKENS
    }
    
    try:
        # Create request
        request = Request(
            API_URL,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        # Send request and get response
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['choices'][0]['message']['content']
    
    except HTTPError as e:
        error_message = e.read().decode('utf-8')
        try:
            error_json = json.loads(error_message)
            return f"API Error ({e.code}): {error_json.get('error', {}).get('message', error_message)}"
        except:
            return f"HTTP Error {e.code}: {e.reason}"
    
    except URLError as e:
        return f"Network Error: {str(e.reason)}"
    
    except json.JSONDecodeError:
        return "Error: Invalid response from API"
    
    except Exception as e:
        return f"Unexpected Error: {str(e)}"

def interactive_mode(api_key):
    """Run in interactive chat mode"""
    print_header()
    print_info("Interactive Mode - Type 'exit' or 'quit' to end session")
    print_info(f"Model: {DEFAULT_MODEL}")
    print(f"{Colors.CYAN}{'-' * 60}{Colors.END}\n")
    
    conversation_count = 0
    
    while True:
        try:
            # Get user input
            prompt = input(f"{Colors.GREEN}You: {Colors.END}").strip()
            
            if not prompt:
                continue
            
            if prompt.lower() in ['exit', 'quit', 'q']:
                print_info(f"Session ended. Total questions: {conversation_count}")
                break
            
            # Show thinking indicator
            print(f"{Colors.YELLOW}🤔 Thinking...{Colors.END}", end='\r')
            
            # Get response
            response = chat_with_gpt(prompt, api_key)
            
            # Clear thinking indicator
            print(" " * 50, end='\r')
            
            # Display response
            print(f"{Colors.BLUE}ChatGPT: {Colors.END}{response}\n")
            
            conversation_count += 1
        
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}Session interrupted by user{Colors.END}")
            break
        except EOFError:
            break

def single_query_mode(prompt, api_key):
    """Process single query and exit"""
    print_header()
    print(f"{Colors.GREEN}Question:{Colors.END} {prompt}\n")
    print(f"{Colors.YELLOW}⏳ Processing...{Colors.END}\n")
    
    response = chat_with_gpt(prompt, api_key)
    
    print(f"{Colors.BLUE}Response:{Colors.END}")
    print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
    print(response)
    print(f"{Colors.CYAN}{'-' * 60}{Colors.END}\n")

def print_help():
    """Print help message"""
    help_text = f"""
{Colors.BOLD}ChatGPT CLI - Usage Guide{Colors.END}

{Colors.GREEN}Basic Usage:{Colors.END}
  python chatgpt_cli.py "Your question here"
  python chatgpt_cli.py -i
  python chatgpt_cli.py --interactive

{Colors.GREEN}Options:{Colors.END}
  -h, --help          Show this help message
  -i, --interactive   Start interactive chat mode
  -v, --version       Show version information

{Colors.GREEN}Examples:{Colors.END}
  python chatgpt_cli.py "Explain quantum computing"
  python chatgpt_cli.py "Write a Python function to sort a list"
  python chatgpt_cli.py -i

{Colors.GREEN}Setup:{Colors.END}
  Set your API key as an environment variable:
  
  Linux/Mac/Termux:
    export OPENAI_API_KEY='your-api-key'
    # Make it permanent:
    echo 'export OPENAI_API_KEY="your-key"' >> ~/.bashrc
    source ~/.bashrc
  
  Windows CMD:
    set OPENAI_API_KEY=your-api-key
    # Make it permanent:
    setx OPENAI_API_KEY "your-api-key"
  
  Windows PowerShell:
    $env:OPENAI_API_KEY='your-api-key'
    # Make it permanent:
    [Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key', 'User')

{Colors.GREEN}System Info:{Colors.END}
  Platform: {platform.system()} {platform.release()}
  Python: {sys.version.split()[0]}
"""
    print(help_text)

def print_version():
    """Print version information"""
    print(f"\n{Colors.BOLD}ChatGPT CLI Client v1.0.0{Colors.END}")
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version}")
    print(f"Model: {DEFAULT_MODEL}\n")

def main():
    """Main application entry point"""
    # Parse arguments
    if len(sys.argv) == 1:
        print_help()
        sys.exit(0)
    
    # Check for flags
    first_arg = sys.argv[1].lower()
    
    if first_arg in ['-h', '--help', 'help']:
        print_help()
        sys.exit(0)
    
    if first_arg in ['-v', '--version', 'version']:
        print_version()
        sys.exit(0)
    
    # Get API key
    api_key = get_api_key()
    
    # Interactive mode
    if first_arg in ['-i', '--interactive', 'interactive']:
        interactive_mode(api_key)
    else:
        # Single query mode
        prompt = " ".join(sys.argv[1:])
        single_query_mode(prompt, api_key)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Program interrupted by user{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print_error(f"Fatal error: {str(e)}")
        sys.exit(1)
