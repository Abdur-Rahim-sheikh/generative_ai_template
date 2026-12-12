from typing import Literal

from pydantic import BaseModel, Field, computed_field, field_validator

from ..utils.image import decode_base64_to_image


class PromptToImage(BaseModel):
    prompt: str
    ratio: Literal["1:1", "2:3", "3:2"]


class PromptAndImageToImage(PromptToImage):
    base64_image: str

    @field_validator("base64_image", mode="before")
    @classmethod
    def base64_image_validator(cls, value: str) -> str:
        try:
            img = decode_base64_to_image(value)
            img.verify()
            return value
        except Exception as e:
            raise ValueError("The image must be a valid base64 image") from e


class PromptAndImageToImageRequest(PromptAndImageToImage):
    batch: int = Field(default=1, ge=1, le=4)

    @computed_field
    @property
    def width(self) -> int:
        x = int(self.ratio.split(":")[0])
        if x == 1:
            return 1024
        multiplier = 512
        return x * multiplier

    @computed_field
    @property
    def height(self) -> int:
        x = int(self.ratio.split(":")[-1])
        if x == 1:
            return 1024
        multiplier = 512
        return x * multiplier


class PromptToImageRequest(PromptToImage):
    batch: int = Field(default=1, ge=1, le=4)

    @computed_field
    @property
    def width(self) -> int:
        x = int(self.ratio.split(":")[0])
        if x == 1:
            return 1024
        multiplier = 512
        return x * multiplier

    @computed_field
    @property
    def height(self) -> int:
        x = int(self.ratio.split(":")[-1])
        if x == 1:
            return 1024
        multiplier = 512
        return x * multiplier
