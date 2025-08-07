from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import Game, TopUpProduct
import json
from datetime import datetime, timedelta
from django.utils import timezone

class ModelTests(TestCase):
    def setUp(self):
        self.game = Game.objects.create(
            name="Test Game",
            game_id="test123",
            is_active=True
        )
        self.product = TopUpProduct.objects.create(
            game=self.game,
            name="Test Product",
            price=100.00,
            in_game_currency="100 coins"
        )

    def test_game_creation(self):
        self.assertEqual(self.game.is_active, True)
        self.assertEqual(str(self.game), "Test Game")

    def test_product_creation(self):
        self.assertEqual(self.product.price, 100.00)
        self.assertEqual(str(self.product), "Test Product (Test Game)")

class APITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.game = Game.objects.create(
            name="Test Game",
            game_id="test123",
            is_active=True
        )
        self.product = TopUpProduct.objects.create(
            game=self.game,
            name="Test Product",
            price=100.00,
            in_game_currency="100 coins"
        )
        self.valid_payload = {
            "gamename": "Test Game",
            "game_id": "test123",
            "product_name": "Test Product",
            "product_id": self.product.id,
            "product_price": 100,
            "user_email": "test@example.com",
            "payment_status": "pending"
        }

    def test_create_valid_order(self):
        response = self.client.post(
            reverse('topup_api'),
            data=json.dumps(self.valid_payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_invalid_game(self):
        payload = self.valid_payload.copy()
        payload['game_id'] = 'invalid'
        response = self.client.post(
            reverse('topup_api'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class DashboardTests(TestCase):
    def setUp(self):
        # Create test data for analytics
        game = Game.objects.create(name="Test Game", game_id="test123", is_active=True)
        product = TopUpProduct.objects.create(
            game=game,
            name="Test Product",
            price=100.00,
            in_game_currency="100 coins"
        )
        # Create orders for different statuses and dates
        TopUpOrder.objects.create(
            product=product,
            user_email="test@example.com",
            status="success",
            created_at=timezone.now() - timedelta(days=1)
        )
        TopUpOrder.objects.create(
            product=product,
            user_email="test@example.com",
            status="failed",
            created_at=timezone.now()
        )

    def test_dashboard_view(self):
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Product")