import os
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate

# Import our custom logic
from tools.transcription import transcribe_audio
from tools.database import query_staff_schedule as db_query_func
from tools.web_search import search_web as web_search_func

# 1. Define the LangChain Tools


@tool
def query_database(name: str) -> str:
    """
    Query the database for a staff member's schedule.
    Use this tool FIRST when the user asks about someone's schedule, roles, or availability.
    """
    return db_query_func(name)


@tool
def web_search(query: str) -> str:
    """
    Search the web for an answer.
    Use this tool as a fallback ONLY if the database does not contain the answer, or for general knowledge questions.
    """
    return web_search_func(query)


tools = [query_database, web_search]

# 2. Initialize the LLM (Using Ollama locally)
# Note: You need to have Ollama running locally with the 'llama3.2' model installed (or change the name below).
llm = ChatOllama(model="llama3.2", temperature=0)

# 3. Create the Agent Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful voice assistant. You listen to user queries and answer them. "
               "You have access to a local SQL database for staff schedules, and a web search tool for general knowledge. "
               "ALWAYS prioritize the database tool if the question seems to be about staff, schedules, or company roles. "
               "If the database doesn't have the answer, or if the question is general, use the web search tool."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 4. Construct the Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)


def main_cli():
    print("==================================================")
    print("🎙️ MCP Voice Agent Started 🎙️")
    print("Press Enter to start recording (or 'q' to quit).")
    print("==================================================")

    while True:
        user_input = input("\\n> ")
        if user_input.lower() == 'q':
            break

        print("\\n[Listening...] Speak now for 5 seconds...")
        # Step 1: Voice Input & Transcription
        transcript = transcribe_audio(duration=5)

        if not transcript:
            print("Could not hear anything clearly. Try again.")
            continue

        # Step 2 & 3: LLM Processing, DB lookup, and Web Fallback
        print("\\n[Thinking...]")
        response = agent_executor.invoke({"input": transcript})

        print("\\n🤖 Agent Response:")
        print(response["output"])


if __name__ == "__main__":
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description="MCP Voice Agent")
    parser.add_argument("--cli", action="store_true", help="Run in Command Line Interface mode instead of GUI.")
    args = parser.parse_args()
    
    if args.cli:
        main_cli()
    else:
        # Import the GUI App and run it
        from PyQt5.QtWidgets import QApplication
        from gui import VoiceAgentApp
        
        app = QApplication(sys.argv)
        window = VoiceAgentApp()
        window.show()
        sys.exit(app.exec_())
