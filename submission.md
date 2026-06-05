Chat Agent Documentation

Overview

This code implements a command-line interface (CLI) chat application powered by Large Language Models (LLMs). It uses the OpenAI Python SDK, but seamlessly redirects the requests to the OpenRouter API, which acts as a unified interface for various open-source and proprietary models.

The core feature of this script is the ChatAgent class, which manages conversation state, limits memory to save context tokens, and provides built-in slash commands for the user.

1. Environment & Setup

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


dotenv: Loads environment variables from a .env file, specifically looking for OPENROUTER_API_KEY to keep credentials secure.

OpenAI Client Customization: By changing the base_url to OpenRouter's endpoint, the script uses the standard OpenAI SDK methods to communicate with non-OpenAI models hosted on OpenRouter.

2. The ChatAgent Class

This class encapsulates the state and behavior of the chatbot.

Initialization (__init__)

model: Specifies which LLM to use (defaults to a free Gemma model).

max_turns: Determines how many back-and-forth conversational turns to remember.

messages: A list of dictionaries representing the conversation history. It initializes with a standard system prompt ({"role": "system", "content": "You are a helpful assistant."}).

last_response: Stores the raw API response object, which is useful for extracting metadata like token usage.

Memory Management (enforce_rolling_buffer)

LLMs have a context limit, and sending too much history costs more tokens. This method acts as a sliding window:

It calculates the maximum allowed length of the message array: 1 (system prompt) + (2 * max_turns).

If the history exceeds this length, it chops off the oldest user-assistant interaction by slicing the list: [self.messages[0]] + self.messages[3:].

Note: Index 0 is the system prompt. Indices 1 and 2 are the oldest User and Assistant messages, respectively. Slicing from 3: effectively forgets the oldest turn while preserving the system instructions.

API Interaction (call_model)

Passes the current messages array to the selected model via the OpenRouter/OpenAI client.

Saves the full response object to self.last_response and returns only the text content string for the user to see.

Main Execution Loop (run)

This method starts the infinite loop that drives the CLI interaction.
It includes several Slash Commands and Features:

Exit/Quit: Typing exit or quit breaks the loop and terminates the program.

/reset: Clears the conversation history, resetting the messages array back to just the system prompt.

/tokens: Checks self.last_response.usage to print out how many prompt and completion tokens were used in the previous API call.

Error Handling: If the API call fails (e.g., due to a network error or rate limit), an exception is caught. Crucially, the script executes self.messages.pop() to remove the user's latest message. This prevents a failed prompt from getting stuck in the chat history and causing subsequent errors.

3. Program Entry Point (__main__)

When the script is executed directly, it presents a startup menu:

It lists a few predefined OpenRouter model IDs (representing free tiers).

The user can select a model by typing 1, 2, or 3, or they can paste their own custom OpenRouter model ID.

Finally, it instantiates the ChatAgent with the chosen model and triggers .run() to start the conversation.