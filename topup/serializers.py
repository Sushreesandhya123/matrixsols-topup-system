from rest_framework import serializers
from .models import TopUpOrder

class TopUpOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = TopUpOrder
        fields = '__all__'
        read_only_fields = ('created_at',)