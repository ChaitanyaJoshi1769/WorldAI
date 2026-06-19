"""AI Assistant Service - LLM Integration and Workflow Orchestration."""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ChatMessage(BaseModel):
    """Chat message model."""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """Chat request model."""
    conversation_id: str
    message: str
    context: dict = {}


class ChatResponse(BaseModel):
    """Chat response model."""
    conversation_id: str
    response: str
    actions: list = []
    timestamp: datetime


class Workflow(BaseModel):
    """Workflow definition."""
    name: str
    steps: list
    description: str = ""


app = FastAPI(
    title="Atlas AI Assistant",
    description="AI Assistant Service for Atlas Worlds",
    version="0.1.0"
)


# In-memory conversation storage (would use database in production)
conversations = {}


class AIAssistant:
    """Claude-powered AI Assistant."""

    def __init__(self):
        self.model = "claude-3-5-sonnet-20241022"
        self.conversation_history = {}

    def chat(self, conversation_id: str, message: str, context: dict = None) -> dict:
        """Process chat message and generate response."""
        if conversation_id not in self.conversation_history:
            self.conversation_history[conversation_id] = []

        # Add user message to history
        self.conversation_history[conversation_id].append({
            "role": "user",
            "content": message
        })

        # System prompt for world building tasks
        system_prompt = """You are an AI Assistant for Atlas Worlds, a platform for building and simulating AI World Models.

You can help users with:
1. Creating and editing 3D worlds
2. Training AI models for world prediction
3. Running simulations
4. Managing datasets
5. Deploying models

When users ask to perform tasks, break them down into steps and suggest what can be done.

Available actions:
- create_world: Create a new world
- load_dataset: Load training data
- start_training: Start model training
- run_simulation: Execute simulation
- deploy_model: Deploy trained model
- generate_terrain: Generate procedural terrain
- populate_entities: Add entities to world

Respond concisely and suggest next steps."""

        # Simulate Claude response (in production, call Claude API)
        response = self._generate_response(message, system_prompt)

        # Add assistant response to history
        self.conversation_history[conversation_id].append({
            "role": "assistant",
            "content": response
        })

        # Extract any suggested actions
        actions = self._extract_actions(response)

        return {
            "response": response,
            "actions": actions,
            "history": self.conversation_history[conversation_id]
        }

    def _generate_response(self, message: str, system_prompt: str) -> str:
        """Generate response from Claude API."""
        # In production, call Claude API
        # For now, return structured response
        lower_msg = message.lower()

        if "create" in lower_msg and "world" in lower_msg:
            return "I can help you create a world! Please specify:\n1. World name\n2. Size (width x height x depth)\n3. Environment type (urban, natural, industrial)\n4. Initial terrain type"

        elif "train" in lower_msg and "model" in lower_msg:
            return "To train a world model, I'll need:\n1. Dataset (images, videos, or sensor data)\n2. Model architecture (Dreamer, Genie, or other)\n3. Training parameters (epochs, batch size, learning rate)\n4. Target hardware (GPU type, memory)"

        elif "simulate" in lower_msg or "run" in lower_msg:
            return "I can run a simulation! Please provide:\n1. World to simulate\n2. Agents/entities to include\n3. Simulation duration\n4. Physics parameters"

        elif "dataset" in lower_msg:
            return "I can help manage datasets. Available options:\n1. Upload new dataset\n2. List existing datasets\n3. Validate dataset\n4. Generate synthetic data\n5. Create dataset splits"

        else:
            return f"I understand you want to: {message}\n\nHow can I help? I can assist with:\n- World creation and editing\n- Model training\n- Simulations\n- Dataset management"

    def _extract_actions(self, response: str) -> list:
        """Extract suggested actions from response."""
        actions = []
        keywords = {
            "create": "create_world",
            "train": "start_training",
            "simulate": "run_simulation",
            "dataset": "load_dataset",
            "deploy": "deploy_model",
        }

        for keyword, action in keywords.items():
            if keyword in response.lower():
                actions.append(action)

        return list(set(actions))  # Remove duplicates


# Global AI assistant instance
ai_assistant = AIAssistant()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "atlas-ai-assistant"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with AI Assistant."""
    try:
        result = ai_assistant.chat(
            request.conversation_id,
            request.message,
            request.context
        )

        return ChatResponse(
            conversation_id=request.conversation_id,
            response=result["response"],
            actions=result["actions"],
            timestamp=datetime.now()
        )
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get conversation history."""
    if conversation_id not in ai_assistant.conversation_history:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {
        "conversation_id": conversation_id,
        "messages": ai_assistant.conversation_history[conversation_id]
    }


@app.post("/workflows")
async def create_workflow(workflow: Workflow):
    """Create and execute workflow."""
    return {
        "workflow_id": "wf_" + str(datetime.now().timestamp()),
        "name": workflow.name,
        "status": "created",
        "steps": workflow.steps
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8009)
