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
