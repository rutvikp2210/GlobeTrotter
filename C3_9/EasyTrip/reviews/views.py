from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count
from .models import Review, ReviewHelpful
from .serializers import ReviewSerializer, CreateReviewSerializer


class ReviewListView(generics.ListAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        item_type = self.request.query_params.get('item_type')
        item_id   = self.request.query_params.get('item_id')
        qs = Review.objects.filter(is_approved=True).select_related('user')
        if item_type:
            qs = qs.filter(item_type=item_type.upper())
        if item_id:
            qs = qs.filter(item_id=item_id)
        return qs.order_by('-created_at')


class CreateReviewView(generics.CreateAPIView):
    serializer_class = CreateReviewSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        review = serializer.save(user=self.request.user)
        # Verify the review if linked to a completed booking by this user
        booking = serializer.validated_data.get('booking')
        if booking and booking.user == self.request.user and booking.status == 'COMPLETED':
            review.is_verified = True
            review.save(update_fields=['is_verified'])
        self._update_avg_rating(review.item_type, review.item_id)

    def _update_avg_rating(self, item_type, item_id):
        agg = (Review.objects
               .filter(item_type=item_type, item_id=item_id, is_approved=True)
               .aggregate(avg=Avg('rating'), total=Count('id')))
        avg   = agg['avg'] or 0
        total = agg['total'] or 0

        if item_type == 'HOTEL':
            from hotels.models import Hotel
            Hotel.objects.filter(id=item_id).update(avg_rating=avg, total_reviews=total)
        elif item_type == 'HOLIDAY':
            from holidays.models import HolidayPackage
            HolidayPackage.objects.filter(id=item_id).update(avg_rating=avg, total_reviews=total)


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)


class MarkReviewHelpfulView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, review_id):
        review = get_object_or_404(Review, id=review_id, is_approved=True)
        _, created = ReviewHelpful.objects.get_or_create(review=review, user=request.user)
        if created:
            Review.objects.filter(id=review_id).update(
                helpful_count=review.helpful_count + 1
            )
            return Response({'message': 'Marked as helpful.'})
        return Response({'message': 'Already marked as helpful.'}, status=400)
