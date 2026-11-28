
from django.shortcuts import render
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth

from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment
from billing.models import Bill
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.contrib.auth.views import LoginView
from django.utils import timezone

@login_required
def dashboard(request):

    context = {
        'total_patients': Patient.objects.count(),
        'total_doctors': Doctor.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'total_bills': Bill.objects.count(),

        'total_revenue': Bill.objects.filter(
            payment_status='Paid'
        ).aggregate(total=Sum('total_amount'))['total'] or 0,

        'paid_bills': Bill.objects.filter(
            payment_status='Paid'
        ).count(),

        'pending_payments': Bill.objects.filter(
            payment_status='Pending'
        ).aggregate(total=Sum('total_amount'))['total'] or 0,

        'recent_appointments': Appointment.objects.select_related(
            'patient', 'doctor'
        ).order_by('-created_at')[:5],
    }

    return render(request, 'dashboard.html', context)

@login_required
@role_required('Doctor')
def doctor_dashboard(request):

    doctor = get_object_or_404(
        Doctor,
        email__iexact=request.user.email
    )

    today = timezone.localdate()

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).select_related(
        'patient'
    ).order_by('-appointment_date', '-appointment_time')

    context = {
        'doctor': doctor,

        'total_appointments': appointments.count(),

        'pending_appointments': appointments.filter(
            status='Pending'
        ).count(),

        'completed_appointments': appointments.filter(
            status='Completed'
        ).count(),

        'today_appointments': appointments.filter(
            appointment_date=today
        ).count(),

        'upcoming_appointments': appointments.filter(
            appointment_date__gt=today
        ).exclude(status='Cancelled').count(),

        'cancelled_appointments': appointments.filter(
            status='Cancelled'
        ).count(),

        'total_patients': appointments.values(
            'patient'
        ).distinct().count(),

        'appointments': appointments,
    }

    return render(
        request,
        'doctor_dashboard.html',
        context
    )


@login_required
@role_required()
def reports(request):

    # Doctor-wise appointment count
    doctor_appointments = Doctor.objects.annotate(
        total_appointments=Count('appointments')
    ).order_by('-total_appointments')

    # Doctor-wise paid revenue
    doctor_revenue = Doctor.objects.annotate(
        total_revenue=Sum(
            'appointments__bills__total_amount',
            filter=Q(appointments__bills__payment_status='Paid')
        )
    ).order_by('-total_revenue')

    # Appointment status count
    appointment_status = Appointment.objects.values(
        'status'
    ).annotate(
        total=Count('id')
    ).order_by('status')

    # Payment status count
    payment_status = Bill.objects.values(
        'payment_status'
    ).annotate(
        total=Count('id')
    ).order_by('payment_status')

    # Monthly paid revenue
    monthly_revenue = Bill.objects.filter(
        payment_status='Paid'
    ).annotate(
        month=TruncMonth('created_at')
    ).values(
        'month'
    ).annotate(
        revenue=Sum('total_amount')
    ).order_by('month')

    context = {
        'doctor_appointments': doctor_appointments,
        'doctor_revenue': doctor_revenue,
        'appointment_status': appointment_status,
        'payment_status': payment_status,
        'monthly_revenue': monthly_revenue,
    }

    return render(request, 'reports.html', context)
@login_required
@role_required()
def export_excel(request):

    workbook = Workbook()

    # Sheet 1: Hospital Summary
    summary = workbook.active
    summary.title = "Hospital Summary"

    summary.append(["CAREPLUS HOSPITAL - SUMMARY"])
    summary.append(["Report", "Total"])
    summary.append(["Total Patients", Patient.objects.count()])
    summary.append(["Total Doctors", Doctor.objects.count()])
    summary.append(["Total Appointments", Appointment.objects.count()])
    summary.append(["Total Bills", Bill.objects.count()])

    total_revenue = Bill.objects.filter(
        payment_status='Paid'
    ).aggregate(total=Sum('total_amount'))['total'] or 0

    summary.append(["Total Paid Revenue", float(total_revenue)])

    # Sheet 2: Doctor Report
    doctor_sheet = workbook.create_sheet("Doctor Report")

    doctor_sheet.append([
        "Doctor Name",
        "Total Appointments",
        "Total Revenue"
    ])

    doctors = Doctor.objects.annotate(
        total_appointments=Count('appointments'),
        total_revenue=Sum(
            'appointments__bills__total_amount',
            filter=Q(appointments__bills__payment_status='Paid')
        )
    )

    for doctor in doctors:
        doctor_sheet.append([
            doctor.name,
            doctor.total_appointments,
            float(doctor.total_revenue or 0)
        ])

    # Sheet 3: Appointment Status
    appointment_sheet = workbook.create_sheet("Appointment Status")

    appointment_sheet.append(["Status", "Total Appointments"])

    appointment_status = Appointment.objects.values(
        'status'
    ).annotate(total=Count('id'))

    for item in appointment_status:
        appointment_sheet.append([
            item['status'],
            item['total']
        ])

    # Sheet 4: Payment Status
    payment_sheet = workbook.create_sheet("Payment Status")

    payment_sheet.append(["Payment Status", "Total Bills"])

    payment_status = Bill.objects.values(
        'payment_status'
    ).annotate(total=Count('id'))

    for item in payment_status:
        payment_sheet.append([
            item['payment_status'],
            item['total']
        ])

    # Sheet 5: Monthly Revenue
    revenue_sheet = workbook.create_sheet("Monthly Revenue")

    revenue_sheet.append(["Month", "Revenue"])

    monthly_revenue = Bill.objects.filter(
        payment_status='Paid'
    ).annotate(
        month=TruncMonth('created_at')
    ).values(
        'month'
    ).annotate(
        revenue=Sum('total_amount')
    ).order_by('month')

    for item in monthly_revenue:
        revenue_sheet.append([
            item['month'].strftime("%B %Y"),
            float(item['revenue'] or 0)
        ])

    # Apply heading formatting
    for sheet in workbook.worksheets:
        sheet.freeze_panes = "A2"

        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="142B49",
                end_color="142B49",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        for column in sheet.columns:
            max_length = max(
                len(str(cell.value or "")) for cell in column
            )
            sheet.column_dimensions[
                column[0].column_letter
            ].width = min(max_length + 5, 35)

    # Download Excel file
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="CarePlus_Hospital_Reports.xlsx"'
    )

    workbook.save(response)

    return response
@login_required
@role_required()
def export_pdf(request):

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        'attachment; filename="CarePlus_Hospital_Reports.pdf"'
    )

    doc = SimpleDocTemplate(
        response,
        pagesize=landscape(A4)
    )

    elements = []
    styles = getSampleStyleSheet()

    # Hospital Heading
    elements.append(
        Paragraph(
            "CAREPLUS HOSPITAL - REPORTS",
            styles['Title']
        )
    )

    elements.append(Spacer(1, 20))

    # Hospital Summary
    elements.append(
        Paragraph("Hospital Summary", styles['Heading2'])
    )

    total_revenue = Bill.objects.filter(
        payment_status='Paid'
    ).aggregate(total=Sum('total_amount'))['total'] or 0

    summary_data = [
        ["Report", "Total"],
        ["Total Patients", Patient.objects.count()],
        ["Total Doctors", Doctor.objects.count()],
        ["Total Appointments", Appointment.objects.count()],
        ["Total Bills", Bill.objects.count()],
        ["Total Paid Revenue", f"Rs. {total_revenue}"],
    ]

    summary_table = Table(summary_data, colWidths=[250, 180])

    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#142B49')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 25))

    # Doctor Report
    elements.append(
        Paragraph("Doctor-wise Appointment Report", styles['Heading2'])
    )

    doctor_data = [
        ["Doctor Name", "Total Appointments", "Total Revenue"]
    ]

    doctors = Doctor.objects.annotate(
        total_appointments=Count('appointments'),
        total_revenue=Sum(
            'appointments__bills__total_amount',
            filter=Q(appointments__bills__payment_status='Paid')
        )
    )

    for doctor in doctors:
        doctor_data.append([
            doctor.name,
            doctor.total_appointments,
            f"Rs. {doctor.total_revenue or 0}"
        ])

    doctor_table = Table(
        doctor_data,
        colWidths=[220, 180, 180]
    )

    doctor_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#142B49')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))

    elements.append(doctor_table)

    doc.build(elements)

    return response


class RoleBasedLoginView(LoginView):
    
    def get_success_url(self):

        user = self.request.user

        if user.is_superuser or user.groups.filter(name='Admin').exists():
            return '/'

        if user.groups.filter(name='Doctor').exists():
            return '/doctor-dashboard/'

        if user.groups.filter(name='Receptionist').exists():
            return '/'

        return '/'