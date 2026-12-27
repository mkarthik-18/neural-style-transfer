import base64
import importlib.util
import io
import unittest
from unittest.mock import patch
from PIL import Image
from fastapi.testclient import TestClient
from styleforge.main import app, SizeLimit
from styleforge.media import decode_image, resize_image, MediaError
from styleforge.engine import EngineUnavailable, EngineBusy

def sample(size=(400,200),color=(124,76,21)):
    b=io.BytesIO()
    Image.new("RGB",size,color).save(b,format="PNG")
    return base64.b64encode(b.getvalue()).decode()

HEADERS={"X-StyleForge":"1"}
class AppTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.payload={"content":sample(),"style":sample((160,210),(20,40,90)),"strength":0,"max_edge":256}
    def test_home_and_status(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertIn("StyleForge",self.client.get("/").text)
        self.assertEqual(self.client.get("/health").json(),{"status":"ok"})
        self.assertIn("configured",self.client.get("/api/status").json())
        self.assertEqual(self.client.get("/assets/samples/mountain-lake.jpg").status_code,200)
    def test_content_preview_real_png(self):
        r=self.client.post("/api/transfer",headers=HEADERS,json=self.payload)
        self.assertEqual(r.status_code,200,r.text if r.status_code!=200 else "")
        self.assertEqual(r.headers["x-render-mode"],"content-preview")
        with Image.open(io.BytesIO(r.content)) as im:
            self.assertEqual(im.size,(256,128))
            self.assertEqual(im.getpixel((20,20)),(124,76,21))
    def test_mutation_header_required(self):
        self.assertEqual(self.client.post("/api/transfer",json=self.payload).status_code,403)
    def test_invalid_media(self):
        r=self.client.post("/api/transfer",headers=HEADERS,json={**self.payload,"content":"not-image"})
        self.assertEqual(r.status_code,400)
    def test_invalid_resolution_and_strength(self):
        for update in ({"max_edge":12345},{"strength":1.5}):
            r=self.client.post("/api/transfer",headers=HEADERS,json={**self.payload,**update})
            self.assertEqual(r.status_code,422)
            self.assertNotIn(self.payload["content"],r.text)
    def test_model_not_ready(self):
        with patch("styleforge.main.engine.render",side_effect=EngineUnavailable("Missing local weights.")):
            r=self.client.post("/api/transfer",headers=HEADERS,json={**self.payload,"strength":0.8})
            self.assertEqual(r.status_code,503)
    def test_busy(self):
        with patch("styleforge.main.engine.render",side_effect=EngineBusy("Busy.")):
            self.assertEqual(self.client.post("/api/transfer",headers=HEADERS,json={**self.payload,"strength":0.8}).status_code,409)
    def test_neural_route_contract_stub(self):
        with patch("styleforge.main.engine.render",return_value=(Image.new("RGB",(32,24)),"adain","cpu")):
            r=self.client.post("/api/transfer",headers=HEADERS,json={**self.payload,"strength":0.8})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.headers["x-render-mode"],"adain")
            self.assertEqual(r.headers["x-device"],"cpu")
    def test_actual_stream_cap(self):
        limited=TestClient(SizeLimit(app,maximum=32))
        r=limited.post("/api/transfer",headers=HEADERS,content=iter([b"a"*20,b"b"*20]))
        self.assertEqual(r.status_code,413)
    def test_no_upscale_and_no_distortion(self):
        im=decode_image(sample((10,7)))
        self.assertEqual(resize_image(im,256).size,(10,7))

@unittest.skipUnless(importlib.util.find_spec("torch"),"Optional PyTorch not installed")
class ModelTests(unittest.TestCase):
    def test_adain_matches_statistics(self):
        import torch
        from styleforge.adain import adaptive_normalize,channel_stats
        torch.manual_seed(1)
        c=torch.rand(1,8,12,11)
        s=torch.rand(1,8,9,10)*2+1
        out=adaptive_normalize(c,s,1)
        m,std=channel_stats(out);sm,ss=channel_stats(s)
        self.assertTrue(torch.allclose(m,sm,atol=1e-5))
        self.assertTrue(torch.allclose(std,ss,atol=1e-3))
        self.assertTrue(torch.allclose(adaptive_normalize(c,s,0),c))
    def test_network_shapes_random_weights(self):
        import torch
        from styleforge.models import Encoder,Decoder
        source=torch.rand(1,3,64,80)
        with torch.no_grad():
            features=Encoder()(source)
            self.assertEqual(len(features),4)
            self.assertEqual(tuple(features[-1].shape),(1,512,8,10))
            self.assertEqual(tuple(Decoder()(features[-1]).shape),tuple(source.shape))

if __name__=="__main__":unittest.main()
