from django.shortcuts import render, redirect, get_object_or_404
from .models import Complainer, Complaint, Staff, Admin, Inventory, Supplier
from django.core.files.storage import FileSystemStorage
from django.utils.crypto import get_random_string
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from django.contrib.auth.hashers import make_password
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from datetime import datetime
from .models import Inventory
from django.db.models import Q
from django.contrib.messages import get_messages
import os
from supabase import create_client, Client

url: str = "https://mkazclemjfffahwutnov.supabase.co"
key: str = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1rYXpjbGVtamZmZmFod3V0bm92Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjgwMTMwOTEsImV4cCI6MjA4MzU4OTA5MX0.5G7ZfoywZ5XY4EKAPsREht4GFB-d2mvEya7flrVfTyE"
supabase: Client = create_client(url, key)



def complainersignup(request):
    # --- Clear leftover messages when loading the signup page (GET) ---
    if request.method != "POST":
        # consume/clear any queued messages so they don't reappear on this page
        list(get_messages(request))

    if request.method == "POST":
        complainerid = request.POST.get("ComplainerID")
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        reenter = request.POST.get("reenterpassword")

        # Server-side password validation
        if password != reenter:
            messages.error(request, "❌ Passwords do not match!")
            return render(request, "complainersignup.html", {"role": "complainer"})

        # Check if ID or email already exists
        if Complainer.objects.filter(complainerid=complainerid).exists():
            messages.error(request, "⚠️ Complainer ID already registered!")
            return render(request, "complainersignup.html", {"role": "complainer"})

        if Complainer.objects.filter(complaineremail=email).exists():
            messages.error(request, "⚠️ Email already registered!")
            return render(request, "complainersignup.html", {"role": "complainer"})

        # Save new complainer
        complainer = Complainer(
            complainerid=complainerid,
            complainername=name,
            complaineremail=email,
            complainerpassword=make_password(password)
        )
        complainer.save()

        messages.success(request, "✅ Registration successful! You can now log in.")
        return redirect("complainer")  # ✅ redirect to login page

    return render(request, "complainersignup.html", {"role": "complainer"})

def staffsignup(request):
    # clear leftover messages when viewing signup page
    if request.method != "POST":
        list(get_messages(request))

    if request.method == "POST":
        email = request.POST.get("email")
        name = request.POST.get("name")
        password = request.POST.get("password")
        reenter = request.POST.get("reenterpassword")

        if password != reenter:
            messages.error(request, "❌ Passwords do not match!")
            return render(request, "staffsignup.html", {"role": "staff"})

        if Staff.objects.filter(staffemail=email).exists():
            messages.error(request, "⚠️ Email already registered!")
            return render(request, "staffsignup.html", {"role": "staff"})

        staff = Staff(
            staffemail=email,
            staffname=name,
            staffpassword=make_password(password)
        )
        staff.save()

        messages.success(request, "✅ Registration successful! You can now log in.")
        return redirect("staff")  # ✅ redirect to login page

    return render(request, "staffsignup.html", {"role": "staff"})

def adminsignup(request):
    if request.method == "POST":
        nric = request.POST.get("NRIC")
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        reenter = request.POST.get("reenterpassword")

        # --- Check password match ---
        if password != reenter:
            messages.error(request, "❌ Passwords do not match!")
            return render(request, "adminsignup.html", {"role": "admin"})

        # --- Check if NRIC already exists ---
        if Admin.objects.filter(adminNRIC=nric).exists():
            messages.error(request, "⚠️ This NRIC is already registered!")
            return render(request, "adminsignup.html", {"role": "admin"})

        # --- Check if email already exists ---
        if Admin.objects.filter(adminemail=email).exists():
            messages.error(request, "⚠️ This email is already registered!")
            return render(request, "adminsignup.html", {"role": "admin"})

        # --- Save new admin ---
        admin = Admin(
            adminNRIC=nric,
            adminname=name,
            adminemail=email,
            adminpassword=make_password(password)
        )
        admin.save()

        # ✅ Success message + redirect (fixes "stuck message" issue)
        messages.success(request, "✅ Admin registration successful! You can now log in.")
        return redirect("adminlogin")

    # Default GET request
    return render(request, "adminsignup.html", {"role": "admin"})



def complainerlogin(request):
    if request.method == "POST":
        complainerid = request.POST.get("complainerid1")
        password = request.POST.get("password1")

        try:
            complainer = Complainer.objects.get(complainerid=complainerid)
        except Complainer.DoesNotExist:
            return render(request, "complainerlogin.html", {
                "error_message": "❌ Invalid Complainer ID or Password."
            })

        # Check password using Django's password hasher
        if check_password(password, complainer.complainerpassword):
            # Store complainer info in session
            request.session["complainer_id"] = complainer.complainerid
            request.session["complainer_name"] = complainer.complainername

            return redirect("complainerdashboard")  # redirect to dashboard
        else:
            return render(request, "complainerlogin.html", {
                "error_message": "❌ Invalid Complainer ID or Password."
            })

    # Default render if not POST
    return render(request, "complainerlogin.html")

def stafflogin(request):
    if request.method == "POST":
        email = request.POST.get("email1")
        password = request.POST.get("password1")

        try:
            staff = Staff.objects.get(staffemail=email)
        except Staff.DoesNotExist:
            return render(request, "stafflogin.html", {
                "error_message": "❌ Invalid Staff Email or Password."
            })

        if check_password(password, staff.staffpassword):
            request.session["staff_email"] = staff.staffemail
            request.session["staff_name"] = staff.staffname
            return redirect("staffdashboard")
        else:
            return render(request, "stafflogin.html", {
                "error_message": "❌ Invalid Staff Email or Password."
            })

    return render(request, "stafflogin.html")

def staffdashboard(request):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # --- Get latest 5 inventories ---
    latest_inventories = Inventory.objects.order_by('-ISN')[:5]

    # --- Get latest 5 complaints ---
    latest_complaints = Complaint.objects.order_by('-created_at')[:5]

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'latest_inventories': latest_inventories,
        'latest_complaints': latest_complaints,
    }
    return render(request, 'staff/staffdashboard.html', context)



def manageinventoryequipment(request):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # --- Handle search query ---
    query = request.GET.get('q', '').strip()
    if query:
        inventories = Inventory.objects.filter(ISN__icontains=query).order_by('inventory_Name')
    else:
        inventories = Inventory.objects.all().order_by('inventory_Name')

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'inventories': inventories,
        'query': query,  # Pass the search term back to template
    }

    return render(request, 'staff/s1manageinventoryequipment.html', context)

def viewinventory(request, ISN):
    # Check if staff is logged in
    if 'staff_email' not in request.session:
        return redirect('staff')  # Redirect to staff login page

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # Get the inventory item
    inventory = get_object_or_404(Inventory, pk=ISN)

    # Pass staff info to template
    context = {
        'inventory': inventory,
        'staff_email': staff_email,
        'staff_name': staff_name,
    }
    return render(request, 'staff/subfunction/s1subviewinventory.html', context)

# Update inventory view
def updateinventory(request, ISN):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    inventory = get_object_or_404(Inventory, pk=ISN)

    if request.method == "POST":
        if request.method == "POST":
            inventory.Category = request.POST.get("Category")
            inventory.inventory_Name = request.POST.get("inventory_Name")   # lowercase 'i'
            inventory.inventory_Model = request.POST.get("inventory_Model")
            inventory.inventory_Note = request.POST.get("inventory_Note")
            supplier_id = request.POST.get("SupplierID")
            inventory.SupplierID = Supplier.objects.get(pk=supplier_id)
            inventory.save()
            messages.success(request, f"✅ Inventory '{inventory.inventory_Name}' updated successfully!")
            return redirect("viewinventorydetail", ISN=inventory.ISN)


    return render(request, "staff/subfunction/s1subupdateinventory.html", {
        "inventory": inventory,
        "staff_name": staff_name,
        "staff_email": staff_email,
        "suppliers": Supplier.objects.all()
    })


# Delete inventory view
def deleteinventory(request, ISN):
    if 'staff_email' not in request.session:
        return redirect('staff')

    inventory = get_object_or_404(Inventory, pk=ISN)
    inventory.delete()
    messages.success(request, f"✅ Inventory '{inventory.inventory_Name}' deleted successfully!")
    return redirect("manageinventoryequipment")


def addnewinventory(request):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')
    suppliers = Supplier.objects.all().order_by('SupplierName')

    if request.method == "POST":
        ISN = request.POST.get("ISN")
        category = request.POST.get("Category")
        inventory_name = request.POST.get("Inventory_Name")
        inventory_model = request.POST.get("Inventory_Model")
        note = request.POST.get("Note")
        supplier_id = request.POST.get("SupplierID")

        if not supplier_id:
            messages.error(request, "❌ Please select a supplier.")
            return redirect('addnewinventory')

        # ✅ Safe way to fetch supplier or show error
        try:
            supplier = Supplier.objects.get(SupplierID=supplier_id)
        except Supplier.DoesNotExist:
            messages.error(request, f"❌ Supplier with ID '{supplier_id}' not found.")
            return redirect('addnewinventory')

        Inventory.objects.create(
            ISN=ISN,
            Category=category,
            inventory_Name=inventory_name,
            inventory_Model=inventory_model,
            inventory_Note=note,
            SupplierID=supplier
        )

        messages.success(request, "✅ New inventory item successfully added.")
        return redirect('manageinventoryequipment')

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'suppliers': suppliers,
    }
    return render(request, 'staff/subfunction/s1subaddnewinventory.html', context)


def viewinventorycomplaint(request):
    # require staff logged in
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # GET params
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'ALL')  # expected: 'ALL', 'VERIFY', 'UNVERIFY'

    # Base queryset
    complaints = Complaint.objects.all()

    # Apply search by complaintID (case-insensitive contains)
    if search_query:
        complaints = complaints.filter(complaintID__icontains=search_query)

    # Apply verification status filter
    if status_filter in ('VERIFY', 'UNVERIFY'):
        complaints = complaints.filter(verification_status=status_filter)

    # Order newest first
    complaints = complaints.order_by('-created_at')

    context = {
        'staff_email': staff_email,
        'staff_name': staff_name,
        'complaints': complaints,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'staff/S1viewinventorycomplaint.html', context)



def viewcomplaintdetail(request, complaint_id):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    complaint = get_object_or_404(Complaint, complaintID=complaint_id)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'verify':
            complaint.verification_status = 'VERIFY'
            complaint.save()
            messages.success(request, f"Complaint {complaint.complaintID} verified successfully.")
            return redirect('viewinventorycomplaint')
        elif action == 'unverify':
            complaint.verification_status = 'UNVERIFY'
            complaint.save()
            messages.info(request, f"Complaint {complaint.complaintID} unverified.")
            return redirect('viewinventorycomplaint')

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'complaint': complaint,
    }
    return render(request, 'staff/subfunction/s1subviewcomplaintdetail.html', context)


def updatecomplaintreport(request):
    # Redirect if staff not logged in
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # Get staff
    staff = Staff.objects.get(staffemail=staff_email)

    # Get all verified complaints
    complaints = Complaint.objects.filter(verification_status="VERIFY").order_by('-created_at')

    # Optional: search by complaint ID
    query = request.GET.get('search')
    if query:
        complaints = complaints.filter(complaintID__icontains=query)

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'complaints': complaints,
    }
    return render(request, 'staff/s1updatecomplaintreport.html', context)


def updatecomplaintstatus(request, complaint_id):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    complaint = get_object_or_404(Complaint, complaintID=complaint_id)

    if request.method == "POST":
        new_status = request.POST.get("complaint_status")
        complaint.complaint_status = new_status
        complaint.save()
        messages.success(request, f"✅ Complaint status updated to '{new_status}'.")
        return redirect('updatecomplaintreport')

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'complaint': complaint,
    }
    return render(request, 'staff/subfunction/s1subupdatecomplaintstatus.html', context)


def managesupplierdetail(request):
    # Redirect to login if not logged in
    if 'staff_email' not in request.session:
        return redirect('staff')  # redirect to staff login page

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # Get the Staff object
    staff = Staff.objects.get(staffemail=staff_email)

    # --- NEW: Handle search query ---
    query = request.GET.get('q', '').strip()  # get ?q=... from URL
    if query:
        suppliers = Supplier.objects.filter(SupplierID__icontains=query).order_by('SupplierName')
    else:
        suppliers = Supplier.objects.all().order_by('SupplierName')

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'suppliers': suppliers,
        'query': query,  # send search term back to template
    }

    return render(request, 'staff/s1managesupplierdetail.html', context)

def viewsupplierdetail(request, supplier_id):
    if 'staff_email' not in request.session:
        return redirect('staff')

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    supplier = get_object_or_404(Supplier, SupplierID=supplier_id)

    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
        'supplier': supplier,
    }
    return render(request, 'staff/subfunction/s1subviewsupplierdetail.html', context)

 
def addnewsupplier(request):
    # Redirect to login if not logged in
    if 'staff_email' not in request.session:
        return redirect('staff')  # redirect to staff login page

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    # When the form is submitted
    if request.method == "POST" and request.POST.get("form_type") == "supplier_form":
        supplier_id = request.POST.get("SupplierID")
        supplier_name = request.POST.get("SupplierName")
        phone_no = request.POST.get("Phone_Number")
        email = request.POST.get("Email")

        # Check if supplier already exists
        if Supplier.objects.filter(SupplierID=supplier_id).exists():
            messages.error(request, f"⚠️ Supplier with ID '{supplier_id}' already exists.")
            return redirect("addnewsupplier")

        # Create the supplier
        Supplier.objects.create(
            SupplierID=supplier_id,
            SupplierName=supplier_name,
            PhoneNo=phone_no,
            Email=email
        )

        messages.success(request, f"✅ Supplier '{supplier_name}' added successfully!")
        return redirect("managesupplierdetail")


    # Show form (GET)
    context = {
        'staff_name': staff_name,
        'staff_email': staff_email,
    }
    return render(request, 'staff/subfunction/s1subaddnewsupplier.html', context)

def updatesupplier(request, supplier_id):
    if 'staff_email' not in request.session:
        return redirect('staff')  # redirect to staff login page

    staff_email = request.session.get('staff_email')
    staff_name = request.session.get('staff_name')

    supplier = get_object_or_404(Supplier, SupplierID=supplier_id)

    if request.method == "POST":
        supplier.SupplierName = request.POST.get("SupplierName")
        supplier.PhoneNo = request.POST.get("PhoneNo")
        supplier.Email = request.POST.get("Email")
        supplier.save()

        messages.success(request, f"✅ Supplier '{supplier.SupplierName}' updated successfully!")
        return redirect("viewsupplierdetail", supplier_id=supplier.SupplierID)

    # Pass staff info to template
    context = {
        "supplier": supplier,
        "staff_name": staff_name,
        "staff_email": staff_email,
    }
    return render(request, "staff/subfunction/S1subupdatesupplier.html", context)



def deletesupplier(request, supplier_id):
    if 'staff_email' not in request.session:
        return redirect('staff')

    supplier = get_object_or_404(Supplier, SupplierID=supplier_id)

    if request.method == "POST":
        supplier_name = supplier.SupplierName
        supplier.delete()
        messages.success(request, f"🗑 Supplier '{supplier_name}' deleted successfully!")
        return redirect("managesupplierdetail")

    return render(request, "s1subdeletesupplier.html", {"supplier": supplier})

def adminlogin(request):
    if request.method == "POST":
        nric = request.POST.get("NRIC1")
        password = request.POST.get("password1")

        try:
            admin = Admin.objects.get(adminNRIC=nric)
        except Admin.DoesNotExist:
            return render(request, "adminlogin.html", {
                "error_message": "❌ Invalid Admin NRIC or Password."
            })

        if check_password(password, admin.adminpassword):
            request.session["admin_nric"] = admin.adminNRIC
            request.session["admin_name"] = admin.adminname
            request.session["admin_email"] = admin.adminemail
            return redirect("admindashboard")
        else:
            return render(request, "adminlogin.html", {
                "error_message": "❌ Invalid Admin NRIC or Password."
            })

    return render(request, "adminlogin.html")

def admindashboard(request):
    # Check session for admin login
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')  # your admin login page name

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Fetch the latest 5 inventories
    latest_inventories = Inventory.objects.all().order_by('-ISN')[:5]

    # Fetch the latest 5 complaints
    latest_complaints = Complaint.objects.all().order_by('-complaintID')[:5]

    # Fetch the latest 5 Supplier
    latest_suppliers = Supplier.objects.all().order_by('-SupplierID')[:5]

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'latest_inventories': latest_inventories,
        'latest_complaints': latest_complaints,
        'latest_suppliers' : latest_suppliers
    }

    return render(request, 'admin/admindashboard.html', context)


def inventoryrecordlist(request):
    # Ensure admin is logged in
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')  # redirect to admin login page name

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Handle search
    query = request.GET.get('q', '').strip()
    if query:
        inventories = Inventory.objects.filter(ISN__icontains=query).order_by('-ISN')
    else:
        inventories = Inventory.objects.all().order_by('-ISN')

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'inventories': inventories,
        'query': query,  # pass the search term back to the template
    }

    return render(request, 'admin/a1inventoryrecordlist.html', context)

def inventoryrecordreport(request):
    # Check session for admin login
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Prepare HTTP response as inline PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Inventory_Report.pdf"'

    # Create PDF document
    pdf = SimpleDocTemplate(response, pagesize=A4)
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        alignment=1,  # Centered
        fontSize=18,
        spaceAfter=10
    )
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['Normal'],
        alignment=1,
        fontSize=11,
        spaceAfter=6,
    )

    # Header
    elements.append(Paragraph("CIMS - Class Inventory Management System", title_style))
    elements.append(Paragraph("Complete Inventory Report", subtitle_style))
    elements.append(Spacer(1, 5))

    # Admin info + date
    info_text = f"""
        <b>Generated by:</b> {admin_name} ({admin_email})<br/>
        <b>Date:</b> {datetime.now().strftime('%d %B %Y, %I:%M %p')}
    """
    elements.append(Paragraph(info_text, styles['Normal']))
    elements.append(Spacer(1, 12))

    # Fetch inventory data with supplier
    inventories = Inventory.objects.select_related('SupplierID').all().order_by('-ISN')

    if not inventories.exists():
        elements.append(Paragraph("No inventory records found.", styles['Normal']))
    else:
        # Table header
        data = [["ISN", "Category", "Name", "Model", "Note", "Supplier ID", "Supplier Name", "Verification"]]

        # Table rows
        for inv in inventories:
            supplier_id = inv.SupplierID.SupplierID if inv.SupplierID else "-"
            supplier_name = inv.SupplierID.SupplierName if inv.SupplierID else "-"
            data.append([
                inv.ISN,
                inv.Category or "-",
                inv.inventory_Name or "-",
                inv.inventory_Model or "-",
                inv.inventory_Note or "-",
                supplier_id,
                supplier_name,
                inv.admin_verification,
            ])

        # Create styled table
        table = Table(data, colWidths=[0.9*inch, 0.9*inch, 1.2*inch, 1.0*inch, 1.2*inch, 0.9*inch, 1.4*inch, 1.0*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
        ]))

        elements.append(table)

    # Build PDF
    pdf.build(elements)
    return response


def inventoryrecordprint(request):
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Use select_related to pull supplier data efficiently
    inventories = Inventory.objects.select_related('SupplierID').all().order_by('-ISN')

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'inventories': inventories,
        'timestamp': datetime.now().strftime('%d %B %Y, %I:%M %p')
    }

    return render(request, 'admin/subfunction/a1subinventoryrecordprint.html', context)




def inventoryapprove(request, isn):
    inventory = get_object_or_404(Inventory, ISN=isn)
    inventory.admin_verification = "APPROVED"
    inventory.save()
    messages.success(request, f"✅ Inventory {inventory.ISN} approved.")
    return redirect('inventoryrecordlist')


# Disapprove inventory
def inventorydisapprove(request, isn):
    inventory = get_object_or_404(Inventory, ISN=isn)
    inventory.admin_verification = "DISAPPROVED"
    inventory.save()
    messages.error(request, f"❌ Inventory {inventory.ISN} disapproved.")
    return redirect('inventoryrecordlist')


# Inventory detail
def inventorydetail(request, isn):
    inventory = get_object_or_404(Inventory, ISN=isn)
    return render(request, 'admin/subfunction/a1subinventorydetailpage.html', {'inventory': inventory})

def inventorycomplaintlist(request):
    # Check session for admin login
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Get search query
    query = request.GET.get('q', '').strip()

    if query:
        complaints = Complaint.objects.filter(complaintID__icontains=query).order_by('-created_at')
    else:
        complaints = Complaint.objects.all().order_by('-created_at')

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'complaints': complaints,
        'query': query,
    }

    return render(request, 'admin/a1inventorycomplaintlist.html', context)

def complaintrecordreport(request):
    # Ensure admin is logged in
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Prepare PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Complaint_Report.pdf"'

    pdf = SimpleDocTemplate(response, pagesize=A4)
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        alignment=1,
        fontSize=18,
        spaceAfter=10
    )
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['Normal'],
        alignment=1,
        fontSize=11,
        spaceAfter=6,
    )

    # Header
    elements.append(Paragraph("CIMS - Class Inventory Management System", title_style))
    elements.append(Paragraph("Complete Complaint Report", subtitle_style))
    elements.append(Spacer(1, 5))

    # Admin info
    info_text = f"""
        <b>Generated by:</b> {admin_name} ({admin_email})<br/>
        <b>Date:</b> {datetime.now().strftime('%d %B %Y, %I:%M %p')}
    """
    elements.append(Paragraph(info_text, styles['Normal']))
    elements.append(Spacer(1, 12))

    # Fetch complaints with complainer info
    complaints = Complaint.objects.select_related('complainer').all().order_by('-created_at')

    if not complaints.exists():
        elements.append(Paragraph("No complaint records found.", styles['Normal']))
    else:
        data = [["Complaint ID", "ISN", "Title", "Complainer", "Status", "Verification", "Date"]]

        for c in complaints:
            complainer_name = c.complainer.name if hasattr(c.complainer, 'name') else "-"
            data.append([
                c.complaintID,
                c.ISN or "-",
                c.title or "-",
                complainer_name,
                c.complaint_status,
                c.verification_status,
                c.created_at.strftime('%d %b %Y, %I:%M %p')
            ])

        table = Table(data, colWidths=[1*inch, 0.8*inch, 1.5*inch, 1.2*inch, 1.1*inch, 1.0*inch, 1.3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
        ]))
        elements.append(table)

    pdf.build(elements)
    return response

def complaintrecordprint(request):
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    complaints = Complaint.objects.select_related('complainer').all().order_by('-created_at')

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'complaints': complaints,
        'timestamp': datetime.now().strftime('%d %B %Y, %I:%M %p')
    }

    return render(request, 'admin/subfunction/a1subcomplaintrecordprint.html', context)

def subcomplaintdetailpage(request, complaintID):
    complaint = get_object_or_404(Complaint, complaintID=complaintID)
    context = {
        'complaint': complaint,
    }
    return render(request, 'admin/subfunction/a1subcomplaintdetailpage.html', context)

def inventorysupplierlist(request):
    # Check session for admin login
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Order newest suppliers first (assuming SupplierID is sequential or time-based)
    suppliers = Supplier.objects.all().order_by('-SupplierID')


    # Get search query
    query = request.GET.get('q', '').strip()

    if query:
        suppliers = Supplier.objects.filter(
            Q(SupplierID__icontains=query) | Q(SupplierName__icontains=query)
        ).order_by('-SupplierID')
    else:
        suppliers = Supplier.objects.all().order_by('-SupplierID')

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'suppliers': suppliers,
        'query': query,  # so we can keep the search text in the input box
    }



    return render(request, 'admin/a1inventorysupplierlist.html', context)

def subsupplierdetailpage(request, SupplierID):
    # Ensure admin is logged in
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Get supplier by ID
    supplier = get_object_or_404(Supplier, SupplierID=SupplierID)

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'supplier': supplier,
    }

    return render(request, 'admin/subfunction/a1subsupplierdetailpage.html', context)

def supplierrecordreport(request):
    # Ensure admin is logged in
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    # Prepare PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Supplier_Report.pdf"'

    pdf = SimpleDocTemplate(response, pagesize=A4)
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        alignment=1,
        fontSize=18,
        spaceAfter=10
    )
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['Normal'],
        alignment=1,
        fontSize=11,
        spaceAfter=6,
    )

    # Header
    elements.append(Paragraph("CIMS - Class Inventory Management System", title_style))
    elements.append(Paragraph("Complete Supplier Report", subtitle_style))
    elements.append(Spacer(1, 5))

    # Admin info
    info_text = f"""
        <b>Generated by:</b> {admin_name} ({admin_email})<br/>
        <b>Date:</b> {datetime.now().strftime('%d %B %Y, %I:%M %p')}
    """
    elements.append(Paragraph(info_text, styles['Normal']))
    elements.append(Spacer(1, 12))

    # Fetch all suppliers (newest first)
    suppliers = Supplier.objects.all().order_by('-SupplierID')

    if not suppliers.exists():
        elements.append(Paragraph("No supplier records found.", styles['Normal']))
    else:
        data = [["Supplier ID", "Supplier Name", "Phone Number", "Email"]]

        for s in suppliers:
            data.append([
                s.SupplierID,
                s.SupplierName,
                s.PhoneNo,
                s.Email
            ])

        # Create table layout
        table = Table(data, colWidths=[1.2*inch, 1.8*inch, 1.3*inch, 2.0*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
        ]))
        elements.append(table)

    pdf.build(elements)
    return response


# ---------------------------------------------------------------------
# 🖨️ SUPPLIER PRINTABLE PAGE (HTML)
# ---------------------------------------------------------------------
def supplierrecordprint(request):
    if 'admin_email' not in request.session:
        messages.warning(request, "⚠️ Please log in first.")
        return redirect('admin')

    admin_name = request.session.get('admin_name')
    admin_email = request.session.get('admin_email')

    suppliers = Supplier.objects.all().order_by('-SupplierID')

    context = {
        'admin_name': admin_name,
        'admin_email': admin_email,
        'suppliers': suppliers,
        'timestamp': datetime.now().strftime('%d %B %Y, %I:%M %p')
    }

    return render(request, 'admin/subfunction/a1subsupplierrecordprint.html', context)


def signup(request):
    return render(request, "signup.html")


def signup(request):
    if request.method == "POST":
        role = request.POST.get("role")
        if role == "complainer":
            return redirect('complainersignup')
        elif role == "staff":
            return redirect('staffsignup')
        elif role == "admin":
            return redirect('adminsignup')
    return render(request,"signup.html")



def complainerdashboard(request):
    # Redirect to login if not logged in
    if 'complainer_id' not in request.session:
        return redirect('complainer')

    complainer_id = request.session.get('complainer_id')
    complainer_name = request.session.get('complainer_name')

    # Get the Complainer object
    complainer = Complainer.objects.get(complainerid=complainer_id)

    # Get all complaints made by this complainer
    complaints = Complaint.objects.filter(complainer=complainer).order_by('-created_at')

    context = {
        'complainer_name': complainer_name,
        'complainer_id': complainer_id,
        'complaints': complaints
    }

    return render(request, 'complainer/complainerdashboard.html', context)


def complainerlogout(request):
    # Clear the session data
    request.session.flush()
    return redirect('complainer')  # redirect to your login page


def stafflogout(request):
    request.session.flush()
    messages.success(request, "✅ You have been logged out.")
    return redirect("staff")

def adminlogout(request):
    request.session.flush()
    messages.success(request, "✅ You have been logged out.")
    return redirect("admin")



def newinventorycomplaint(request):
    # Ensure complainer is logged in
    if 'complainer_id' not in request.session:
        return redirect('complainer')

    if request.method == 'POST' and 'submit_complaint' in request.POST:
        complainer_id = request.session.get('complainer_id')
        
        try:
            complainer = Complainer.objects.get(complainerid=complainer_id)
        except Complainer.DoesNotExist:
            messages.error(request, "User session invalid. Please log in again.")
            return redirect('complainer')

        # Generate unique ID and collect form data
        complaint_id = "C" + get_random_string(length=6).upper()
        ISN = request.POST.get('ISN')
        title = request.POST.get('Title')
        description = request.POST.get('Description')
        photo_proof = request.FILES.get('PhotoProof')

        # Validate required text fields
        if not (ISN and title and description):
            messages.error(request, "Please fill in all required fields (ISN, Title, Description).")
            return redirect('newinventorycomplaint')

        photo_url = None
        
        # --- Supabase Storage Logic ---
        if photo_proof:
            try:
                # 1. Reset file pointer to prevent uploading 0 bytes
                photo_proof.seek(0)
                
                # 2. Prepare file metadata
                file_ext = os.path.splitext(photo_proof.name)[1]
                # Store in a subfolder 'complaints/' for organization
                file_path = f"complaints/{complaint_id}{file_ext}"
                
                # 3. Upload to the 'complaint_photos' bucket
                # IMPORTANT: Ensure bucket is PUBLIC and has INSERT policies enabled
                file_data = photo_proof.read()
                supabase.storage.from_('complaint_photos').upload(
                    path=file_path,
                    file=file_data,
                    file_options={"content-type": photo_proof.content_type}
                )
                
                # 4. Retrieve the Public URL
                photo_url = supabase.storage.from_('complaint_photos').get_public_url(file_path)
                
            except Exception as e:
                # Log the error for debugging
                print(f"Supabase Upload Error: {e}")
                messages.warning(request, "Complaint saved, but image upload failed.")

        # Save record to Database with the URL string
        Complaint.objects.create(
            complaintID=complaint_id,
            complainer=complainer,
            ISN=ISN,
            title=title,
            description=description,
            photo_proof=photo_url  # Stores the HTTPS link from Supabase
        )

        messages.success(request, "✅ Complaint submitted successfully!")
        return redirect('complainerdashboard')

    return render(request, 'complainer/c1newinventorycomplaint.html')


def trackcomplaintstatus(request):
    complaint = None
    query = None

    if request.method == 'POST':
        query = request.POST.get('complaintID')
        try:
            complaint = Complaint.objects.get(complaintID__iexact=query)
        except Complaint.DoesNotExist:
            complaint = None

    return render(request, 'complainer/c1trackcomplaintstatus.html', {
        'complaint': complaint,
        'query': query,
    })

#Newly added function

def manage_users(request):
    # Check if user is either Staff OR Admin
    staff_email = request.session.get('staff_email')
    admin_nric = request.session.get('admin_nric')

    if not staff_email and not admin_nric:
        messages.warning(request, "⚠️ Unauthorized access. Please log in.")
        return redirect('stafflogin') # Adjust to your login route

    # Identify the current user's role and display info
    if admin_nric:
        role = 'admin'
        display_name = request.session.get('admin_name')
        display_id = admin_nric
    else:
        role = 'staff'
        display_name = request.session.get('staff_name')
        display_id = staff_email

    if request.method == "POST":
        target_role = request.POST.get("role")
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        
        # 2.2.1 Handle Admin creation (Only Admins can create Admins)
        if target_role == "admin":
            if role != 'admin':
                messages.error(request, "❌ Staff are not authorized to create Admin accounts.")
            else:
                nric = request.POST.get("NRIC")
                if Admin.objects.filter(adminNRIC=nric).exists():
                    messages.error(request, "⚠️ Admin NRIC already exists.")
                else:
                    Admin.objects.create(
                        adminNRIC=nric, adminname=name,
                        adminemail=email, adminpassword=make_password(password)
                    )
                    messages.success(request, f"✅ Admin {name} added successfully!")

        # 2.1.1 Handle Staff creation
        elif target_role == "staff":
            if Staff.objects.filter(staffemail=email).exists():
                messages.error(request, "⚠️ Staff email already exists.")
            else:
                Staff.objects.create(
                    staffemail=email, staffname=name,
                    staffpassword=make_password(password)
                )
                messages.success(request, f"✅ Staff {name} added successfully!")

        # 2.1.1 Handle Complainer creation
        elif target_role == "complainer":
            comp_id = request.POST.get("ComplainerID")
            if Complainer.objects.filter(complainerid=comp_id).exists():
                messages.error(request, "⚠️ Complainer ID already exists.")
            else:
                Complainer.objects.create(
                    complainerid=comp_id, complainername=name,
                    complaineremail=email, complainerpassword=make_password(password)
                )
                messages.success(request, f"✅ Complainer {name} added successfully!")

    context = {
        'role': role,
        'display_name': display_name,
        'display_id': display_id,
        # Keep original context keys for template compatibility
        'staff_name': display_name, 
        'staff_email': display_id,
        'all_staff': Staff.objects.all(),
        'all_admins': Admin.objects.all(),
        'all_complainers': Complainer.objects.all(),
    }
    return render(request, 's1manageusers.html', context)

def user_detail(request, role, user_id):
    # 1. Access Control: Allow both Staff and Admin sessions
    current_staff = request.session.get('staff_email')
    current_admin = request.session.get('admin_nric')

    if not current_staff and not current_admin:
        messages.error(request, "Please login to access this page.")
        return redirect('stafflogin')

    # 2. Pull target user data
    user_data = None
    if role == 'staff':
        user_data = get_object_or_404(Staff, staffemail=user_id)
        display_id = user_data.staffemail
        display_name = user_data.staffname
    elif role == 'admin':
        user_data = get_object_or_404(Admin, adminNRIC=user_id)
        display_id = user_data.adminNRIC
        display_name = user_data.adminname
    elif role == 'complainer':
        user_data = get_object_or_404(Complainer, complainerid=user_id)
        display_id = user_data.complainerid
        display_name = user_data.complainername

    # 3. Handle POST actions with Permission Checks
    if request.method == 'POST':
        # Permission Check: ONLY Admins can modify/delete other Admin accounts
        if role == 'admin' and not current_admin:
            messages.error(request, "❌ Unauthorized: Only Administrators can manage Admin accounts.")
            return redirect('manage_users')

        # Password Reset Logic
        if 'reset_password' in request.POST:
            default_pwd = make_password("password")
            if role == 'staff':
                user_data.staffpassword = default_pwd
            elif role == 'admin':
                user_data.adminpassword = default_pwd
            elif role == 'complainer':
                user_data.complainerpassword = default_pwd
            
            user_data.save()
            messages.success(request, f"✅ Password for {display_name} reset to 'password'.")
            return redirect('manage_users')

        # Delete Account Logic (CRUD)
        elif 'delete_user' in request.POST:
            user_data.delete()
            messages.warning(request, f"⚠️ Account for {display_name} has been permanently deleted.")
            return redirect('manage_users')

    # Determine display info for the header
    context_role = 'admin' if current_admin else 'staff'
    context_name = request.session.get('admin_name') if current_admin else request.session.get('staff_name')
    context_id = current_admin if current_admin else current_staff

    return render(request, 'staff/subfunction/s1subuserdetail.html', {
        'role': role, # target user role
        'user_data': user_data,
        'display_id': display_id,
        'display_name': display_name,
        'current_user_role': context_role, # logged in user role
        'staff_name': context_name,
        'staff_email': context_id,
    })



def user_profile(request):
    # Identify user role from session
    role = None
    user_obj = None
    
    if request.session.get('staff_email'):
        role = 'staff'
        user_obj = Staff.objects.get(staffemail=request.session['staff_email'])
        display_name = user_obj.staffname
        display_id = user_obj.staffemail
    elif request.session.get('admin_nric'):
        role = 'admin'
        user_obj = Admin.objects.get(adminNRIC=request.session['admin_nric'])
        display_name = user_obj.adminname
        display_id = user_obj.adminNRIC
    elif request.session.get('complainer_id'):
        role = 'complainer'
        user_obj = Complainer.objects.get(complainerid=request.session['complainer_id'])
        display_name = user_obj.complainername
        display_id = user_obj.complainerid
    else:
        messages.error(request, "Please login to view your profile.")
        return redirect('stafflogin') # Default fallback

    # Handle Password Change
    if request.method == "POST":
        current_pwd = request.POST.get('current_password')
        new_pwd = request.POST.get('new_password')
        confirm_pwd = request.POST.get('confirm_password')

        # Get existing hashed password based on role
        stored_pwd = ""
        if role == 'staff': stored_pwd = user_obj.staffpassword
        elif role == 'admin': stored_pwd = user_obj.adminpassword
        elif role == 'complainer': stored_pwd = user_obj.complainerpassword

        # Validation logic
        if not check_password(current_pwd, stored_pwd):
            messages.error(request, "Current password is incorrect.")
        elif new_pwd != confirm_pwd:
            messages.error(request, "New passwords do not match.")
        else:
            # Hash and Save
            hashed_new = make_password(new_pwd)
            if role == 'staff': user_obj.staffpassword = hashed_new
            elif role == 'admin': user_obj.adminpassword = hashed_new
            elif role == 'complainer': user_obj.complainerpassword = hashed_new
            
            user_obj.save()
            messages.success(request, "Password updated successfully!")

    return render(request, 'user_profile.html', {
        'role': role,
        'display_name': display_name,
        'display_id': display_id,
    })