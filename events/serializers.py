from rest_framework import serializers

from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class EventSerializer(serializers.ModelSerializer):
    # Read-only nested details (no extra queries thanks to select_related)
    category_detail = CategorySerializer(source="category", read_only=True)
    organizer_email = serializers.EmailField(source="organizer.email", read_only=True)
    registered_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "organizer",        # write: organizer user id
            "organizer_email",  # read-only
            "category",         # write: category id
            "category_detail",  # read-only
            "location",
            "start_date",
            "price",
            "max_capacity",
            "is_active",
            "registered_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_registered_count(self, obj):
        # Uses the annotated value from the view when available (no extra query)
        count = getattr(obj, "registered_count", None)
        return count if count is not None else obj.registrations.count()

    # ---- Validation of incoming payloads (returns 400 when invalid) ----
    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("Max capacity must be at least 1.")
        return value
