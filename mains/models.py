from django.contrib.auth.hashers import make_password, check_password
from django.db import models


class Complainer(models.Model):
    complainerid = models.CharField(max_length=20, primary_key=True)
    complainername = models.CharField(max_length=100)
    complaineremail = models.EmailField()
    complainerpassword = models.CharField(max_length=128)

class Staff(models.Model):
    staffemail = models.EmailField(primary_key=True)
    staffname = models.CharField(max_length=100)
    staffpassword = models.CharField(max_length=128)

class Admin(models.Model):
    adminNRIC = models.CharField(max_length=12, primary_key=True)
    adminname = models.CharField(max_length=100)
    adminemail = models.EmailField()
    adminpassword = models.CharField(max_length=128)

class Complaint(models.Model):
    complaintID = models.CharField(primary_key=True, max_length=10, editable=False)
    complainer = models.ForeignKey(Complainer, on_delete=models.CASCADE)
    ISN = models.CharField(max_length=100, null=True, blank=True)
    title = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True,blank=True)
    photo_proof = models.ImageField(upload_to='complaint_photos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    verification_status = models.CharField(max_length=8, default="UNVERIFY")
    complaint_status = models.CharField(max_length=20, default="UNRESOLVED")

    def save(self, *args, **kwargs):
    # Auto-generate complaintID if not set
        if not self.complaintID:
            last_complaint = Complaint.objects.order_by('complaintID').last()
            if not last_complaint:
                new_id = 'C0001'
            else:
                last_id = int(last_complaint.complaintID[1:])  # remove 'C' prefix
                new_id = f"C{last_id + 1:04d}"
            self.complaintID = new_id
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.complaintID} - {self.title}"

class Supplier(models.Model):
    SupplierID = models.CharField(primary_key=True, max_length=20)
    SupplierName = models.CharField(max_length=100)
    PhoneNo = models.CharField(max_length=12)
    Email = models.EmailField()

    def __str__(self):
     # Return a clean string instead of "Supplier object (123)"
        return self.SupplierID

class Inventory(models.Model):
    ISN = models.CharField(primary_key=True, max_length=100)
    Category = models.CharField(max_length=50, null=True, blank=True)
    inventory_Name = models.CharField(max_length=100, null=True, blank=True)
    inventory_Model = models.CharField(max_length=100, null=True, blank=True)
    inventory_Note = models.CharField(max_length=100, null=True, blank=True)
    SupplierID = models.ForeignKey(Supplier, on_delete=models.CASCADE, null=True, blank=True)
    admin_verification = models.CharField(max_length=12, default= "DISAPPROVED")

    def __str__(self):
        return f"{self.ISN} - {self.inventory_Name}"






def set_password(self, raw_password):
    self.complainerpassword = make_password(raw_password)

def check_password(self, raw_password):
    return check_password(raw_password, self.complainerpassword)