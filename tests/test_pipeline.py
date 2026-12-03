import unittest, tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from twin.measurements import measurements,densities
from twin import pipeline
from web import app
class TestTwin(unittest.TestCase):
    def test_data(self):
        rows=list(measurements(10,4473)); self.assertEqual(len(rows),4464)
        self.assertAlmostEqual(rows[0]['corrente']['A'],88.799)
        self.assertAlmostEqual(densities({'A':180,'B':180,'C':180})['B'],-707106.7811865,places=5)
    def test_publish(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); png=root/'test.png'; Image.new('RGB',(10,10)).save(png)
            with patch.object(pipeline,'RUNTIME',root),patch.object(pipeline,'PUBLISHED',root/'published'),patch.object(app,'RUNTIME',root),patch.object(app,'PUBLISHED',root/'published'):
                client=app.app.test_client(); self.assertEqual(client.get('/api/medicoes').status_code,503)
                self.assertEqual(client.get('/').status_code,200)
                data=next(measurements(10,10)); first=pipeline.publish(data,png,'replay')
                second=pipeline.publish(next(measurements(11,11)),png,'replay')
                self.assertEqual(client.get('/api/medicoes').json['image_id'],second['image_id'])
                for item in (first,second):
                    with client.get('/api/images/'+item['image_id']) as response: self.assertEqual(response.status_code,200)
                with self.assertRaises(Exception): pipeline.publish(data,root/'missing.png','replay')
                self.assertEqual(client.get('/api/medicoes').json['case'],11)
if __name__=='__main__': unittest.main()
