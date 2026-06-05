import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

class ChatAgent:
    def __init__(self, model="google/gemini-2.0-flash-exp:free", max_turns=5):
        self.model = model
        self.max_turns = max_turns
        self.messages = [{"role": "system", "content": "You are a helpful assistant."}]
        self.last_response = None
        self._buffer_throttle_limit = 42  

    def enforce_rolling_buffer(self):
        max_length = 1 + (2 * self.max_turns)
        
        while len(self.messages) > max_length:
            self.messages = [self.messages[0]] + self.messages[3:]

    def call_model(self):
        response = client.chat.completions.create(
            model=self.model,
            messages=self.messages
        )
        self.last_response = response
        return response.choices[0].message.content

    def run(self):
        print(f"Chat started using model: {self.model}")
        print(f"Rolling buffer set to {self.max_turns} turns.")
        print("Type 'exit' to quit, '/reset' to clear history, or '/tokens' to see usage.\n")

        while True:
            user_text = input("You: ")
            
            # Handle commands
            if user_text.lower() in ['exit', 'quit']:
                print("Chat ended. Goodbye!")
                break
            
            if user_text.lower() == '/reset':
                self.messages = [{"role": "system", "content": "You are a helpful assistant."}]
                print("--- History Cleared! ---\n")
                continue
                
            if user_text.lower() == '/tokens':
                if self.last_response is not None:
                    print(f"--- Token Usage: {self.last_response.usage} ---\n")
                else:
                    print("--- No API calls have been made yet! ---\n")
                continue

            
            self.messages.append({"role": "user", "content": user_text})
            
            self.enforce_rolling_buffer()
            try:
                bot_reply = self.call_model()
                print(f"Bot: {bot_reply}\n")
                
                self.messages.append({"role": "assistant", "content": bot_reply})
                
            except Exception as e:
                print(f"An error occurred: {e}")
                self.messages.pop()

if __name__ == "__main__":
    print("Welcome to the Agentic Chat Interface!")
    print("Available models:")
    print("1. google/gemma-4-31b-it:free(Default)")
    print("2. openai/gpt-oss-120b:free")
    print("3. nvidia/nemotron-3-super-120b-a12b:free")
    
    choice = input("\nEnter model number or exact OpenRouter ID (press Enter for default): ")
    
    model_id = "google/gemma-4-31b-it:free"
    if choice == "2":
        model_id = "openai/gpt-oss-120b:free"
    elif choice == "3":
        model_id = "nvidia/nemotron-3-super-120b-a12b:free"
    elif len(choice) > 1:
        model_id = choice
    agent = ChatAgent(model=model_id, max_turns=5)
    agent.run()