from pydantic import BaseModel

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    agent: str
    response: str

class MemorySaveRequest(BaseModel):
    query: str
    response: str

