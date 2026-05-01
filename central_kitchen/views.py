from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "中央厨房菜品标准化系统"
        return context


def home(request):
    return render(request, "home.html", {"page_title": "中央厨房菜品标准化系统"})
