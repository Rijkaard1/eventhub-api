from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import EventFilter
from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class EventViewSet(viewsets.ModelViewSet):
    """Full CRUD for events.

    GET    /api/events/            list (filter, search, order)
    POST   /api/events/            create          -> 201
    GET    /api/events/{id}/       retrieve        -> 200 / 404
    PUT    /api/events/{id}/       update          -> 200 / 400
    PATCH  /api/events/{id}/       partial update  -> 200
    DELETE /api/events/{id}/       delete          -> 204
    """

    # Optimized: JOIN for category/organizer, one extra query for attendees
    queryset = (
        Event.objects.with_details()
        .annotate(registered_count=Count("registrations", distinct=True))
        .order_by("start_date", "id")
    )
    serializer_class = EventSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = EventFilter
    search_fields = ["title", "description", "location"]
    ordering_fields = ["price", "start_date", "title"]

    @action(detail=False, methods=["get"], url_path="cheap-or-webdev")
    def cheap_or_webdev(self, request):
        """Price < 50 OR category slug is 'webdev' (Q objects)."""
        qs = Event.objects.cheap_or_webdev().select_related("category", "organizer")
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="over-capacity")
    def over_capacity(self, request):
        """Registered attendees > max_capacity (F expression)."""
        qs = Event.objects.over_capacity().select_related("category", "organizer")
        return Response(self.get_serializer(qs, many=True).data)
