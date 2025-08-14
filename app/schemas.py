from pydantic import BaseModel, HttpUrl, field_validator # pyright: ignore[reportMissingImports]

class ShortenRequest(BaseModel):
    url: str
    custom_code: str | None = None

    @field_validator("url")
    @classmethod
    def ensure_scheme(cls, v: str):
        v = v.strip()
        if v.startswith("http://") or v.startswith("https://"):
            return v
        return "http://" + v  # add default scheme for user convenience

class ShortURLRead(BaseModel):
    id: int
    short_code: str
    original_url: str
    short_url: str
