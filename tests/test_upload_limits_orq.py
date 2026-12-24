"""Validación de imágenes antes de consultar el modelo. Sin llamadas externas."""
import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["AVES_MODO_DEMO"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "Main"))
from app import app


class ImageUploadTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_reject_extension_before_processing(self):
        for route in ("/busca", "/identificar"):
            with self.subTest(route=route), patch("app.obtener_color_dominante") as color:
                result = self.client.post(route, data={"imagen": (io.BytesIO(b"x"), "bird.txt")})
                self.assertEqual(result.status_code, 400)
                color.assert_not_called()

    def test_reject_image_over_five_mib(self):
        for route in ("/busca", "/identificar"):
            with self.subTest(route=route), patch("app.obtener_color_dominante") as color:
                result = self.client.post(route, data={"imagen": (io.BytesIO(b"x" * (5 * 1024 * 1024 + 1)), "bird.png")})
                self.assertEqual(result.status_code, 400)
                color.assert_not_called()

    def test_unreadable_image_is_client_error(self):
        for route in ("/busca", "/identificar"):
            with self.subTest(route=route), patch("app.obtener_color_dominante", return_value=None):
                result = self.client.post(route, data={"imagen": (io.BytesIO(b"invalid"), "bird.png")})
                self.assertEqual(result.status_code, 400)

    def test_whole_request_bounded(self):
        with patch("app.obtener_color_dominante") as color:
            result = self.client.post("/identificar", data={"imagen": (io.BytesIO(b"x" * (6 * 1024 * 1024 + 1)), "bird.png")})
            self.assertEqual(result.status_code, 413)
            color.assert_not_called()


if __name__ == "__main__":
    unittest.main()
