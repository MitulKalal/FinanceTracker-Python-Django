from django.test import TestCase


class DocumentationTests(TestCase):
    def test_root_redirects_to_swagger_ui(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/api/docs/swagger/')

    def test_openapi_schema_is_available(self):
        response = self.client.get('/api/schema/?format=json')
        self.assertEqual(response.status_code, 200)

        payload = response.json()
        self.assertEqual(payload['info']['title'], 'Finance Tracker API')
        self.assertIn('/api/auth/login/', payload['paths'])
        self.assertIn('/api/transactions/export/', payload['paths'])
        self.assertIn('/api/analytics/overview/', payload['paths'])

    def test_swagger_ui_page_loads(self):
        response = self.client.get('/api/docs/swagger/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="swagger-ui"')

    def test_redoc_page_loads(self):
        response = self.client.get('/api/docs/redoc/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<redoc spec-url="/api/schema/"></redoc>', html=True)
