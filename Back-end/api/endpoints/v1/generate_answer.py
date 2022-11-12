from fastapi import APIRouter
from models.generate_answer import GenerationResponse, GenerationRequest, ErrorResponse
from fastapi.responses import JSONResponse
from langchain_core.messages import HumanMessage
from agents.builder import build_graph
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

router = APIRouter()
graph = build_graph()
logging.info('Loaded graph')

@router.post("/generate-stream/", response_model=GenerationResponse, responses={500: {"model": ErrorResponse}})
async def generation_streaming(request: GenerationRequest, thread_id: str = "111222"):
    query = request.query
    logging.info(f'Received Query - {query} & thread_id - {thread_id}')
    state = {'messages': [HumanMessage(content=query)]}
    config = {"configurable": {"thread_id": thread_id, "recursion_limit": 10}}
    response = graph.invoke(input=state, config=config)
    logging.info('Generated Answer from Graph')
    dialog_states = response['dialog_state']
    dialog_state = dialog_states[-1] if dialog_states else 'primary_assistant'
    messages = response['messages'][-1].content
    return JSONResponse({'dialog_state': dialog_state if dialog_state else '', 'answer': messages if messages else ''})
