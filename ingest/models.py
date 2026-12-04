from pydantic import BaseModel, Field, ConfigDict

class FilingMetadata(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  source: str = Field(min_length=1)
  fiscal_year: int = Field(gt=0)
  source_url: str = Field(min_length=1)

class Document(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  text: str = Field(min_length=1)
  metadata: FilingMetadata

class Chunk(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  text: str = Field(min_length=1)
  metadata: FilingMetadata
  chunk_index: int = Field(ge=0)
  token_count: int = Field(gt=0)

class Hit(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  chunk_id: int = Field(ge=1)
  source: str = Field(min_length=1)
  fiscal_year: int = Field(gt=0)
  chunk_index: int = Field(ge=0)
  text: str = Field(min_length=1)
  score: float = Field(ge=-1, le=1)

class Generation(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  text: str
  input_tokens: int = Field(gt=0)
  output_tokens: int = Field(gt=0)

class Citation(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  company: str
  chunk_id: int
  passage: str

class AskResponse(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)

  answer: str
  citations: list[Citation]
  latency_ms: int = Field(ge=0)
  cost_usd: float = Field(ge=0)


class AskRequest(BaseModel):
  model_config = ConfigDict(frozen=True, strict=True)
  
  question: str = Field(min_length=1)