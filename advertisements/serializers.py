from django.contrib.auth.models import User
from rest_framework import serializers

from advertisements.models import Advertisement, AdvertisementStatusChoices


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name',
                  'last_name',)


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""
    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at', )

    def create(self, validated_data):
        """Метод для создания"""
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        user = self.context["request"].user
        open_count = Advertisement.objects.filter(
            creator=user, 
            status=AdvertisementStatusChoices.OPEN
        ).count()
        status = data.get('status', AdvertisementStatusChoices.OPEN)
        if status == AdvertisementStatusChoices.OPEN and open_count >= 10:
            raise serializers.ValidationError(
            "У пользователя не может быть больше 10 объявлений со статусом OPEN"
            )
    
        return data
