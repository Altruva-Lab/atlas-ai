"""
Simple inference API for ATLAS-AI using FastAPI.
Optional - install with: pip install fastapi uvicorn
"""

from typing import Optional
from pydantic import BaseModel
import json


class CausalReasoningRequest(BaseModel):
    """Request schema for causal reasoning."""
    question: str
    context: Optional[str] = None
    max_tokens: int = 512
    temperature: float = 0.5


class CausalReasoningResponse(BaseModel):
    """Response schema for causal reasoning."""
    question: str
    answer: str
    model_name: str


class CausalChainRequest(BaseModel):
    """Request schema for explaining causal chains."""
    concept: str
    max_tokens: int = 512


class PredictionRequest(BaseModel):
    """Request schema for breakthrough prediction."""
    current_state: str
    max_tokens: int = 256


def create_app(model):
    """
    Create FastAPI app for inference.
    
    Args:
        model: Loaded CausalReasoner instance
    
    Returns:
        FastAPI app
    """
    try:
        from fastapi import FastAPI
    except ImportError:
        raise ImportError("FastAPI is required for the API. Install with: pip install fastapi uvicorn")
    
    app = FastAPI(
        title="ATLAS-AI Inference API",
        description="API for causal reasoning about AI evolution",
        version="0.1.0",
    )
    
    @app.get("/health")
    async def health():
        """Health check endpoint."""
        return {"status": "healthy", "model": model.model_name}
    
    @app.post("/reason", response_model=CausalReasoningResponse)
    async def reason(request: CausalReasoningRequest):
        """Answer a causal reasoning question."""
        answer = model.reason(
            request.question,
            context=request.context,
            max_new_tokens=request.max_tokens,
            temperature=request.temperature,
        )
        return CausalReasoningResponse(
            question=request.question,
            answer=answer,
            model_name=model.model_name,
        )
    
    @app.post("/explain-causal-chain", response_model=CausalReasoningResponse)
    async def explain_causal_chain(request: CausalChainRequest):
        """Explain the causal chain to a concept."""
        answer = model.explain_causal_chain(
            request.concept,
            max_new_tokens=request.max_tokens,
        )
        return CausalReasoningResponse(
            question=f"Explain the causal chain to {request.concept}",
            answer=answer,
            model_name=model.model_name,
        )
    
    @app.post("/predict-breakthrough", response_model=CausalReasoningResponse)
    async def predict_breakthrough(request: PredictionRequest):
        """Predict the next breakthrough."""
        answer = model.predict_next_breakthrough(
            request.current_state,
            max_new_tokens=request.max_tokens,
        )
        return CausalReasoningResponse(
            question="What is the next likely breakthrough?",
            answer=answer,
            model_name=model.model_name,
        )
    
    @app.post("/why", response_model=CausalReasoningResponse)
    async def answer_why(request: CausalChainRequest):
        """Answer 'why' questions about AI evolution."""
        answer = model.answer_why_question(
            request.concept,
            max_new_tokens=request.max_tokens,
        )
        return CausalReasoningResponse(
            question=f"Why did {request.concept} become necessary?",
            answer=answer,
            model_name=model.model_name,
        )
    
    return app


def run_api_server(
    model_path: str,
    host: str = "0.0.0.0",
    port: int = 8000,
) -> None:
    """
    Run the inference API server.
    
    Args:
        model_path: Path to fine-tuned model
        host: Server host
        port: Server port
    """
    try:
        import uvicorn
        from ..models import CausalReasoner
    except ImportError:
        raise ImportError(
            "Required packages missing. Install with: "
            "pip install fastapi uvicorn transformers torch"
        )
    
    # Load model
    print(f"Loading model from {model_path}...")
    model = CausalReasoner.from_pretrained(model_path)
    
    # Create app
    app = create_app(model)
    
    # Run server
    print(f"Starting API server on http://{host}:{port}")
    uvicorn.run(app, host=host, port=port)
