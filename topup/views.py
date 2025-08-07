from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import timedelta
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Game, TopUpProduct, TopUpOrder
from .serializers import TopUpOrderSerializer

@method_decorator(csrf_exempt, name='dispatch')
class TopUpAPIView(APIView):
    """API endpoint for game top-up orders"""
    
    def post(self, request):
        data = request.data
        
        try:
            # Validate game exists and is active
            game = Game.objects.get(
                name=data.get('gamename'),
                game_id=data.get('game_id'),
                is_active=True
            )
            
            # Validate product exists and belongs to this game
            product = TopUpProduct.objects.get(
                id=data.get('product_id'),
                game=game
            )
            
            # Validate product details match
            if (product.name != data.get('product_name') or 
                float(product.price) != float(data.get('product_price'))):
                return Response(
                    {"error": "Product details mismatch"},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
            # Create the order
            order = TopUpOrder.objects.create(
                user_email=data.get('user_email'),
                product=product,
                status=data.get('payment_status', 'pending')
            )
            
            serializer = TopUpOrderSerializer(order)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Game.DoesNotExist:
            return Response(
                {"error": "Game not found or inactive"},
                status=status.HTTP_400_BAD_REQUEST
            )
        except TopUpProduct.DoesNotExist:
            return Response(
                {"error": "Product not found for this game"},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

@login_required
@user_passes_test(lambda u: u.is_staff)
def dashboard(request):
    """Staff-only analytics dashboard"""
    
    # Top 5 most purchased products
    top_products = TopUpProduct.objects.annotate(
        order_count=Count('topuporder')
    ).order_by('-order_count')[:5]
    
    # Last 7 days revenue (successful orders only)
    seven_days_ago = timezone.now() - timedelta(days=7)
    daily_revenue = TopUpOrder.objects.filter(
        status='success',
        created_at__gte=seven_days_ago
    ).values('created_at__date').annotate(
        total_revenue=Sum('product__price')
    ).order_by('created_at__date')
    
    # Current month failed payments
    today = timezone.now()
    failed_payments = TopUpOrder.objects.filter(
        status='failed',
        created_at__year=today.year,
        created_at__month=today.month
    ).count()
    
    context = {
        'top_products': top_products,
        'daily_revenue': daily_revenue,
        'failed_payments': failed_payments,
        'current_month': today.strftime("%B %Y"),
    }
    
    return render(request, 'dashboard.html', context)