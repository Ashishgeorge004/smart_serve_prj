from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class User(AbstractUser):
    ROLE_CHOICES = (("USER", "User"), ("ADMIN", "Admin"))
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="USER")
    phone = models.CharField(max_length=20, blank=True)

    def save(self, *args, **kwargs):
        # Staff/superuser accounts are administrators in the SmartServe portal.
        if self.is_superuser or self.is_staff:
            self.role = "ADMIN"
        super().save(*args, **kwargs)

    @property
    def is_portal_admin(self):
        return self.role == "ADMIN" and (self.is_staff or self.is_superuser)

class Complaint(models.Model):
    CATEGORY_CHOICES = [
        ("Electrical", "Electrical"), ("Plumbing", "Plumbing"),
        ("Air Conditioning", "Air Conditioning"), ("Cleaning", "Cleaning"),
        ("Other", "Other"),
    ]
    PRIORITY_CHOICES = [("Low", "Low"), ("Normal", "Normal"), ("High", "High"), ("Urgent", "Urgent")]
    STATUS_CHOICES = [
        ("Submitted", "Submitted"), ("In Progress", "In Progress"),
        ("On Hold", "On Hold"), ("Resolved", "Resolved"), ("Closed", "Closed"),
    ]
    ticket_id = models.CharField(max_length=12, unique=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="complaints")
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    location = models.CharField(max_length=160)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="Normal")
    description = models.TextField(max_length=2000)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Submitted")
    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            last = Complaint.objects.order_by("-id").first()
            self.ticket_id = f"SS-{(last.id + 1) if last else 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_id} - {self.title}"

class ComplaintAttachment(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="attachments")
    image = models.ImageField(upload_to="complaints/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.complaint.ticket_id

class Notice(models.Model):
    title = models.CharField(max_length=180)
    message = models.TextField()
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
