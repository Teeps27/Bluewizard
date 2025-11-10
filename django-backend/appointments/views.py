"""Views for appointments app."""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone as django_timezone

from .models import Customer, Appointment
from .serializers import (
    CustomerSerializer,
    AppointmentSerializer,
    AppointmentCreateSerializer
)


class CustomerViewSet(viewsets.ModelViewSet):
    """ViewSet for customers."""

    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter customers with optional search."""
        queryset = Customer.objects.all()

        # Optional filters
        search = self.request.query_params.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search) |
                Q(email__icontains=search) |
                Q(phone__icontains=search)
            )

        return queryset.order_by('-created_at')


    @action(detail=True, methods=['get'])
    def appointments(self, request, pk=None):
        """Get all appointments for a customer."""
        customer = self.get_object()
        appointments = Appointment.objects.filter(
            customer=customer
        ).order_by('-scheduled_datetime')

        serializer = AppointmentSerializer(appointments, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search customers by name, email, or phone."""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'results': []})

        customers = Customer.objects.filter(
            Q(full_name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query)
        )[:20]

        serializer = self.get_serializer(customers, many=True)
        return Response({'results': serializer.data})


class AppointmentViewSet(viewsets.ModelViewSet):
    """ViewSet for appointments."""

    queryset = Appointment.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        """Use different serializer for create action."""
        if self.action == 'create':
            return AppointmentCreateSerializer
        return AppointmentSerializer

    def get_queryset(self):
        """Filter appointments with various options."""
        queryset = Appointment.objects.all()

        # Filter by company or individual
        company_id = self.request.query_params.get('company_id')
        individual_id = self.request.query_params.get('individual_id')

        if company_id:
            queryset = queryset.filter(company_id=company_id)
        elif individual_id:
            queryset = queryset.filter(individual_id=individual_id)

        # Filter by status
        appointment_status = self.request.query_params.get('status')
        if appointment_status:
            queryset = queryset.filter(status=appointment_status)

        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if start_date:
            queryset = queryset.filter(scheduled_datetime__gte=start_date)
        if end_date:
            queryset = queryset.filter(scheduled_datetime__lte=end_date)

        # Filter by technician
        technician_id = self.request.query_params.get('technician_id')
        if technician_id:
            queryset = queryset.filter(assigned_technician_id=technician_id)

        return queryset.order_by('-scheduled_datetime')

    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm an appointment."""
        appointment = self.get_object()

        if appointment.status != 'pending':
            return Response({
                'status': 'error',
                'message': 'Only pending appointments can be confirmed'
            }, status=status.HTTP_400_BAD_REQUEST)

        appointment.status = 'confirmed'
        appointment.save()

        return Response({
            'status': 'success',
            'message': 'Appointment confirmed',
            'appointment': AppointmentSerializer(appointment).data
        })

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an appointment."""
        appointment = self.get_object()
        cancellation_reason = request.data.get('reason', '')

        if appointment.status in ['completed', 'cancelled']:
            return Response({
                'status': 'error',
                'message': f'Cannot cancel {appointment.status} appointment'
            }, status=status.HTTP_400_BAD_REQUEST)

        appointment.status = 'cancelled'
        appointment.cancellation_reason = cancellation_reason
        appointment.cancelled_at = django_timezone.now()
        appointment.save()

        return Response({
            'status': 'success',
            'message': 'Appointment cancelled',
            'appointment': AppointmentSerializer(appointment).data
        })

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark appointment as completed."""
        appointment = self.get_object()

        if appointment.status != 'in_progress':
            return Response({
                'status': 'error',
                'message': 'Only in-progress appointments can be completed'
            }, status=status.HTTP_400_BAD_REQUEST)

        appointment.status = 'completed'
        appointment.completed_at = django_timezone.now()
        appointment.actual_duration = request.data.get('actual_duration', appointment.estimated_duration)
        appointment.actual_cost = request.data.get('actual_cost', appointment.estimated_cost)
        appointment.completion_notes = request.data.get('completion_notes', '')
        appointment.save()

        return Response({
            'status': 'success',
            'message': 'Appointment completed',
            'appointment': AppointmentSerializer(appointment).data
        })

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Mark appointment as in-progress."""
        appointment = self.get_object()

        if appointment.status != 'confirmed':
            return Response({
                'status': 'error',
                'message': 'Only confirmed appointments can be started'
            }, status=status.HTTP_400_BAD_REQUEST)

        appointment.status = 'in_progress'
        appointment.save()

        return Response({
            'status': 'success',
            'message': 'Appointment started',
            'appointment': AppointmentSerializer(appointment).data
        })

    @action(detail=True, methods=['post'])
    def assign_technician(self, request, pk=None):
        """Assign a technician to the appointment."""
        appointment = self.get_object()
        technician_id = request.data.get('technician_id')

        if not technician_id:
            return Response({
                'status': 'error',
                'message': 'technician_id required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Validate technician belongs to company
        from accounts.models import TeamMember
        try:
            technician = TeamMember.objects.get(
                member_id=technician_id,
                company=appointment.company
            )
        except TeamMember.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Technician not found or does not belong to company'
            }, status=status.HTTP_400_BAD_REQUEST)

        appointment.assigned_technician = technician
        appointment.save()

        return Response({
            'status': 'success',
            'message': 'Technician assigned',
            'appointment': AppointmentSerializer(appointment).data
        })

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        """Add customer rating and feedback."""
        appointment = self.get_object()

        if appointment.status != 'completed':
            return Response({
                'status': 'error',
                'message': 'Only completed appointments can be rated'
            }, status=status.HTTP_400_BAD_REQUEST)

        rating = request.data.get('rating')
        feedback = request.data.get('feedback', '')

        if not rating or not (1 <= int(rating) <= 5):
            return Response({
                'status': 'error',
                'message': 'Rating must be between 1 and 5'
            }, status=status.HTTP_400_BAD_REQUEST)

        appointment.customer_rating = rating
        appointment.customer_feedback = feedback
        appointment.save()

        return Response({
            'status': 'success',
            'message': 'Rating submitted',
            'appointment': AppointmentSerializer(appointment).data
        })

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming appointments."""
        queryset = self.get_queryset().filter(
            status__in=['pending', 'confirmed'],
            scheduled_datetime__gte=django_timezone.now()
        ).order_by('scheduled_datetime')[:20]

        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data})

    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's appointments."""
        today = django_timezone.now().date()
        queryset = self.get_queryset().filter(
            scheduled_datetime__date=today
        ).order_by('scheduled_datetime')

        serializer = self.get_serializer(queryset, many=True)
        return Response({'results': serializer.data})

