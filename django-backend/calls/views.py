"""Views for calls app."""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Count, Avg
from django.utils import timezone as django_timezone

from .models import CallLog, AuditLog
from .serializers import (
    CallLogSerializer,
    CallLogCreateSerializer,
    AuditLogSerializer,
    AuditLogCreateSerializer
)


class CallLogViewSet(viewsets.ModelViewSet):
    """ViewSet for call logs."""

    queryset = CallLog.objects.filter(deleted_at__isnull=True)
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        """Use different serializer for create action."""
        if self.action == 'create':
            return CallLogCreateSerializer
        return CallLogSerializer

    def get_queryset(self):
        """Filter call logs with various options."""
        queryset = CallLog.objects.filter(deleted_at__isnull=True)

        # Filter by company or individual
        company_id = self.request.query_params.get('company_id')
        individual_id = self.request.query_params.get('individual_id')

        if company_id:
            queryset = queryset.filter(company_id=company_id)
        elif individual_id:
            queryset = queryset.filter(individual_id=individual_id)

        # Filter by customer
        customer_id = self.request.query_params.get('customer_id')
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)

        # Filter by outcome
        outcome = self.request.query_params.get('outcome')
        if outcome:
            queryset = queryset.filter(outcome=outcome)

        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if start_date:
            queryset = queryset.filter(call_datetime__gte=start_date)
        if end_date:
            queryset = queryset.filter(call_datetime__lte=end_date)

        # Filter by sentiment
        sentiment = self.request.query_params.get('sentiment')
        if sentiment:
            queryset = queryset.filter(customer_sentiment=sentiment)

        return queryset.order_by('-call_datetime')

    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        """Soft delete a call log (GDPR compliance)."""
        call_log = self.get_object()
        call_log.soft_delete()
        return Response({'status': 'Call log marked as deleted'})

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent call logs."""
        queryset = self.get_queryset()[:20]
        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data})

    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's call logs."""
        today = django_timezone.now().date()
        queryset = self.get_queryset().filter(call_datetime__date=today)
        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data})

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get call statistics."""
        queryset = self.get_queryset()

        # Overall stats
        total_calls = queryset.count()

        # Average duration
        avg_duration = queryset.aggregate(avg=Avg('duration'))['avg'] or 0

        # Sentiment breakdown
        sentiment_stats = {
            'positive': queryset.filter(customer_sentiment='positive').count(),
            'neutral': queryset.filter(customer_sentiment='neutral').count(),
            'negative': queryset.filter(customer_sentiment='negative').count()
        }

        # Outcome breakdown
        outcome_stats = queryset.values('outcome').annotate(
            count=Count('outcome')
        ).order_by('-count')[:10]

        # Follow-up required
        follow_up_required = queryset.filter(follow_up_required=True).count()

        return Response({
            'total_calls': total_calls,
            'average_duration_seconds': avg_duration,
            'sentiment': sentiment_stats,
            'top_outcomes': list(outcome_stats),
            'follow_up_required': follow_up_required
        })

    @action(detail=True, methods=['get'])
    def transcript(self, request, pk=None):
        """Get call transcript."""
        call_log = self.get_object()
        return Response({
            'call_id': call_log.call_id,
            'transcript': call_log.transcript,
            'ai_summary': call_log.ai_summary,
            'outcome': call_log.outcome,
            'customer_sentiment': call_log.customer_sentiment
        })

    @action(detail=True, methods=['get'])
    def recording(self, request, pk=None):
        """Get call recording URL."""
        call_log = self.get_object()

        if not call_log.call_recording_url:
            return Response({
                'status': 'error',
                'message': 'No recording available for this call'
            }, status=status.HTTP_404_NOT_FOUND)

        return Response({
            'call_id': call_log.call_id,
            'recording_url': call_log.call_recording_url,
            'duration': call_log.duration
        })


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for audit logs (read-only for security)."""

    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter audit logs."""
        queryset = AuditLog.objects.all()

        # Filter by user type
        user_type = self.request.query_params.get('user_type')
        if user_type:
            queryset = queryset.filter(user_type=user_type)

        # Filter by user ID
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)

        # Filter by action
        action = self.request.query_params.get('action')
        if action:
            queryset = queryset.filter(action=action)

        # Filter by entity type
        entity_type = self.request.query_params.get('entity_type')
        if entity_type:
            queryset = queryset.filter(entity_type=entity_type)

        # Filter by entity ID
        entity_id = self.request.query_params.get('entity_id')
        if entity_id:
            queryset = queryset.filter(entity_id=entity_id)

        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)

        return queryset.order_by('-created_at')

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent audit logs."""
        queryset = self.get_queryset()[:50]
        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data})

    @action(detail=False, methods=['get'])
    def by_entity(self, request):
        """Get audit logs for a specific entity."""
        entity_type = request.query_params.get('entity_type')
        entity_id = request.query_params.get('entity_id')

        if not entity_type or not entity_id:
            return Response({
                'status': 'error',
                'message': 'entity_type and entity_id required'
            }, status=status.HTTP_400_BAD_REQUEST)

        queryset = self.get_queryset().filter(
            entity_type=entity_type,
            entity_id=entity_id
        )

        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data})


class CreateAuditLogView(APIView):
    """View for creating audit logs (used internally by the system)."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Create an audit log entry."""
        serializer = AuditLogCreateSerializer(data=request.data)

        if serializer.is_valid():
            # Add IP address and user agent from request if not provided
            data = serializer.validated_data.copy()
            if not data.get('ip_address'):
                data['ip_address'] = self.get_client_ip(request)
            if not data.get('user_agent'):
                data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:255]

            serializer = AuditLogCreateSerializer(data=data)
            if serializer.is_valid():
                audit_log = serializer.save()
                return Response({
                    'status': 'success',
                    'log_id': audit_log.log_id
                }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_client_ip(self, request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
