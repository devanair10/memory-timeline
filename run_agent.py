"""Chat with the Memory Timeline agent in the terminal.

Local mode (default): needs only GEMINI_API_KEY in .env. Memory of you lasts while the program runs.
Cloud mode: set AGENT_ENGINE_ID (+ GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION) to use
Vertex AI Memory Bank, so the agent remembers you across runs and devices.
"""
import asyncio
import os

from dotenv import load_dotenv

load_dotenv()

from google.adk.memory import InMemoryMemoryService, VertexAiMemoryBankService  # noqa: E402
from google.adk.runners import Runner  # noqa: E402
from google.adk.sessions import InMemorySessionService  # noqa: E402
from google.genai import types  # noqa: E402

from timeline_agent.agent import root_agent  # noqa: E402

APP, USER = "memory_timeline", os.getenv("USER_ID", "me")


def memory_service():
    if os.getenv("AGENT_ENGINE_ID"):
        print("memory: Vertex AI Memory Bank")
        return VertexAiMemoryBankService(
            project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
            agent_engine_id=os.getenv("AGENT_ENGINE_ID"))
    print("memory: local (in-memory, lasts while this program runs)")
    return InMemoryMemoryService()


async def main():
    sessions = InMemorySessionService()
    runner = Runner(app_name=APP, agent=root_agent, session_service=sessions,
                    memory_service=memory_service())
    session = await sessions.create_session(app_name=APP, user_id=USER)
    print("Ask about AI companies or your watchlist. Type 'new' for a fresh session, 'quit' to exit.")
    while True:
        text = input("you> ").strip()
        if text == "quit":
            break
        if text == "new":  # new session: proves facts come back from memory, not chat history
            session = await sessions.create_session(app_name=APP, user_id=USER)
            print("(new session started)")
            continue
        msg = types.Content(role="user", parts=[types.Part(text=text)])
        async for event in runner.run_async(user_id=USER, session_id=session.id, new_message=msg):
            if event.is_final_response() and event.content and event.content.parts:
                print("agent>", "".join(p.text or "" for p in event.content.parts))


if __name__ == "__main__":
    asyncio.run(main())
