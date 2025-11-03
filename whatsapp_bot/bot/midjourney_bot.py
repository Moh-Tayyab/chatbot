from pydantic import BaseModel, Field
from dotenv import load_dotenv
import asyncio, os
from agents import (
    Agent,
    Runner,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    RunContextWrapper,
)
from agents.run import RunConfig
from rich import print

load_dotenv()

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Initialize model and config
model = OpenAIChatCompletionsModel(
    model="gpt-4o-mini",
    openai_client=AsyncOpenAI(api_key=OPENAI_API_KEY)
)

config = RunConfig(model=model)


# Define output type for agent responses
class AgentResponse(BaseModel):
    response: str = Field(description="The agent's response to the user query")


class MidjourneyBot:
    def __init__(self):
        self.system_prompts = {
            "order_tracking": "You are an order tracking assistant. Provide updates on orders and help users with their tracking inquiries.",
            "appointment_scheduling": "You are an appointment scheduling assistant. Help users book, reschedule, or cancel appointments.",
            "faq": "You are a helpful FAQ assistant. Answer common questions concisely and accurately.",
            "default": "You are a general AI assistant. Provide helpful and informative responses to user queries."
        }
        self.agents = {}

    def _get_or_create_agent(self, agent_type: str = "default") -> Agent:
        """Get or create an agent of the specified type."""
        if agent_type not in self.agents:
            system_message = self.system_prompts.get(agent_type, self.system_prompts["default"])
            
            agent = Agent(
                name=f"{agent_type}_agent",
                instructions=system_message,
                output_type=AgentResponse,
                model=model,
                # tools can be supplied here if needed, e.g. web_lookup, order_db, calendar, etc.
            )
            self.agents[agent_type] = agent
        
        return self.agents[agent_type]

    async def generate_response(self, message: str, agent_type: str = "default") -> str:
        """
        Uses the OpenAI Agents SDK to generate responses based on agent type.
        """
        try:
            agent = self._get_or_create_agent(agent_type)
            
            # Run the agent
            result = await Runner.run(
                agent,
                input=message,
                run_config=config
            )
            
            # Extract response from the output
            output_text = result.final_output.response if result.final_output else str(result)
            
            return output_text

        except Exception as e:
            print(f"Error generating response for agent_type {agent_type}: {e}")
            return "I apologize, but I encountered an error while trying to generate a response."


async def main():
    bot = MidjourneyBot()
    
    # Example usage with different agent types
    test_queries = [
        ("default", "Hello, how are you?"),
        ("faq", "What are your business hours?"),
        ("order_tracking", "Can you track my order?"),
        ("appointment_scheduling", "I need to book an appointment"),
    ]
    
    for agent_type, query in test_queries:
        print(f"\n[bold cyan]Agent Type:[/bold cyan] {agent_type}")
        print(f"[bold cyan]Query:[/bold cyan] {query}")
        
        response = await bot.generate_response(query, agent_type)
        print(f"[bold green]Response:[/bold green] {response}")


if __name__ == "__main__":
    asyncio.run(main())