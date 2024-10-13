import PIL.Image
from PIL.Image import Image
import requests
import io


class ImageCaptioning(object):
    def __init__(self, key: str, api_url: str) -> None:
        self.KEY = key
        self.API_URL = api_url

    def query(self, file_bytes) -> str:
        headers = {"Authorization": self.KEY}
        response = requests.post(self.API_URL, headers=headers, data=file_bytes)
        return response.json()[0]["generated_text"]


class CaptionToImage(object):
    def __init__(self, key: str, api_url: str) -> None:
        self.KEY = key
        self.API_URL = api_url

    def query(self, payload) -> Image:
        headers = {"Authorization": self.KEY}
        response = requests.post(self.API_URL, headers=headers, json=payload)
        return PIL.Image.open(io.BytesIO(response.content))

