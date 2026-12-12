import asyncio
from random import randint

from PIL import Image

from ...interfaces import BaseImageGenerator
from ...utils.image import encode_image_to_base64


class DummyImageGenerator(BaseImageGenerator):
    """
    Dummy Image Generator
    """

    def __init__(self, delay: float = 0.25, should_fail: bool = False):
        self.DUMMY_IMAGE_DELAY = delay
        self.SHOULD_FAIL = should_fail

    async def _get_images(self, width: int, height: int, batch):
        await asyncio.sleep(self.DUMMY_IMAGE_DELAY)
        if self.SHOULD_FAIL:
            raise RuntimeError("Simulated image generator failed")
        images = []
        for _ in range(batch):
            r, g = 127, 127
            b = randint(1, 255)
            image = Image.new("RGB", (width, height), (r, g, b))
            images.append(encode_image_to_base64(image))
        return images

    async def generate(self, prompt, width, height, batch=1) -> list[str]:
        return await self._get_images(width, height, batch)

    async def edit(self, prompt, reference_image, width, height, batch=1) -> list[str]:
        return await self._get_images(width, height, batch)
