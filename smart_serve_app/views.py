from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, FormView
from .models import Complaint, ComplaintAttachment, Notice, User
from .forms import UserSignupForm, UserLoginForm, ComplaintForm, ComplaintUpdateForm, NoticeForm
from .decorators import AdminRequiredMixin, UserRequiredMixin

class LoginView(FormView):
    template_name = "smart_serve_app/login.html"
    form_class = UserLoginForm

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("admin_dashboard" if request.user.role == "ADMIN" else "dashboard")
        return super().get(request, *args, **kwargs)

    def form_valid(self, form):
        identifier = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        candidate = User.objects.filter(Q(username__iexact=identifier) | Q(email__iexact=identifier)).first()
        user = authenticate(self.request, username=candidate.username if candidate else identifier, password=password)
        if user and user.role == "USER" and user.is_active:
            login(self.request, user)
            return redirect("dashboard")
        messages.error(self.request, "Invalid user credentials. Admins must use the admin login.")
        return self.form_invalid(form)

class SignupView(FormView):
    template_name = "smart_serve_app/login.html"
    form_class = UserSignupForm
    success_url = reverse_lazy("dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["signup_mode"] = True
        return context

    def form_valid(self, form):
        user = form.save()
        login(self.request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(self.request, "Your account has been created.")
        return redirect(self.success_url)

class AdminLoginView(FormView):
    template_name = "smart_serve_app/admin_login.html"
    form_class = UserLoginForm
    success_url = reverse_lazy("admin_dashboard")

    def form_valid(self, form):
        identifier = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        candidate = User.objects.filter(Q(username__iexact=identifier) | Q(email__iexact=identifier)).first()
        user = authenticate(self.request, username=candidate.username if candidate else identifier, password=password)
        if user and user.role == "ADMIN" and (user.is_staff or user.is_superuser) and user.is_active:
            login(self.request, user)
            return redirect(self.success_url)
        messages.error(self.request, "Invalid administrator credentials.")
        return self.form_invalid(form)

class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect("login")

class DashboardView(LoginRequiredMixin, UserRequiredMixin, TemplateView):
    template_name = "smart_serve_app/dashboard.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        qs = Complaint.objects.filter(user=self.request.user)
        ctx.update(total_count=qs.count(), open_count=qs.exclude(status__in=["Resolved","Closed"]).count(),
                   resolved_count=qs.filter(status="Resolved").count(), recent_complaints=qs[:5],
                   notices=Notice.objects.filter(is_published=True)[:3])
        return ctx

class ComplaintListView(LoginRequiredMixin, UserRequiredMixin, ListView):
    model = Complaint
    template_name = "smart_serve_app/complaints.html"
    context_object_name = "complaints"
    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user)

class ComplaintCreateView(LoginRequiredMixin, UserRequiredMixin, CreateView):
    model = Complaint
    form_class = ComplaintForm
    template_name = "smart_serve_app/raise_complaint.html"
    success_url = reverse_lazy("complaints")
    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        for image in self.request.FILES.getlist("images")[:5]:
            ComplaintAttachment.objects.create(complaint=self.object, image=image)
        messages.success(self.request, f"Complaint {self.object.ticket_id} submitted.")
        return response

class ComplaintDetailView(LoginRequiredMixin, UserRequiredMixin, DetailView):
    model = Complaint
    template_name = "smart_serve_app/ticket_details.html"
    context_object_name = "complaint"
    def get_queryset(self):
        return Complaint.objects.filter(user=self.request.user)

class NoticeListView(LoginRequiredMixin, ListView):
    template_name = "smart_serve_app/notice_board.html"
    context_object_name = "notices"
    def get_queryset(self):
        if self.request.user.role == "ADMIN":
            return Notice.objects.all()
        return Notice.objects.filter(is_published=True)

class AdminDashboardView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    template_name = "smart_serve_app/admin_dashboard.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(total_complaints=Complaint.objects.count(),
                   pending_complaints=Complaint.objects.exclude(status__in=["Resolved","Closed"]).count(),
                   total_users=User.objects.filter(role="USER").count(),
                   recent_complaints=Complaint.objects.select_related("user")[:8])
        return ctx

class AdminComplaintListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    template_name = "smart_serve_app/admin_complaints.html"
    context_object_name = "complaints"
    def get_queryset(self):
        qs = Complaint.objects.select_related("user")
        status = self.request.GET.get("status")
        if status:
            qs = qs.filter(status=status)
        return qs

class AdminComplaintUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Complaint
    form_class = ComplaintUpdateForm
    template_name = "smart_serve_app/admin_update_complaint.html"
    success_url = reverse_lazy("admin_complaints")
    def form_valid(self, form):
        messages.success(self.request, "Complaint updated successfully.")
        return super().form_valid(form)

class AdminNoticeListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    template_name = "smart_serve_app/admin_notices.html"
    context_object_name = "notices"
    queryset = Notice.objects.all()

class AdminNoticeCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = Notice
    form_class = NoticeForm
    template_name = "smart_serve_app/admin_notice_form.html"
    success_url = reverse_lazy("admin_notices")
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Notice published.")
        return super().form_valid(form)

class AdminNoticeDeleteView(LoginRequiredMixin, AdminRequiredMixin, View):
    def post(self, request, pk):
        get_object_or_404(Notice, pk=pk).delete()
        messages.success(request, "Notice deleted.")
        return redirect("admin_notices")
