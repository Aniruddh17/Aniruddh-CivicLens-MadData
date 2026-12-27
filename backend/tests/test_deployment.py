"""Model-free backend integration checks (no network or OpenAI calls)."""
import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient


class DeploymentTest(unittest.TestCase):
    def test_api_without_model(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            os.environ['CIVICLENS_DB_PATH'] = str(root / 'data' / 'test.db')
            os.environ['CIVICLENS_UPLOAD_DIR'] = str(root / 'uploads')
            os.environ['CIVICLENS_MODEL_PATH'] = str(root / 'missing.pt')
            from main import app
            with TestClient(app) as client:
                self.assertEqual(client.get('/healthz').json(), {'status': 'ok'})
                self.assertEqual(client.get('/complaints').json(), [])
                self.assertEqual(client.get('/stats').json()['total'], 0)
                result = client.post('/submit', json={
                    'issue_type': 'Pothole', 'severity': 'Medium', 'description': 'test',
                    'department': 'Roads', 'lat': 0, 'lng': 0,
                })
                self.assertEqual(result.status_code, 200)
                identifier = result.json()['complaint_id']
                self.assertEqual(client.get(f'/complaints/{identifier}').json()['issue_type'], 'Pothole')
                self.assertEqual(client.patch(f'/complaints/{identifier}/status', json={'status': 'Resolved'}).status_code, 200)
                self.assertEqual(client.get('/stats').json()['by_status']['Resolved'], 1)
                self.assertEqual(client.delete(f'/complaints/{identifier}').status_code, 200)
                self.assertEqual(client.post('/report', files={'file': ('test.jpg', b'not-a-photo', 'image/jpeg')}).status_code, 503)


if __name__ == '__main__':
    unittest.main()
