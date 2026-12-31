from pydantic import BaseModel, ConfigDict, HttpUrl


class ShortenURLRequest(BaseModel):
    model_config = ConfigDict(url_preserve_empty_path=True)

    long_url: HttpUrl