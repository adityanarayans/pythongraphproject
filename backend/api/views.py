from django.http import JsonResponse
from django.conf import settings
import pandas as pd
from pathlib import Path


BASE_DIR = Path(settings.BASE_DIR).parent
DATA_DIR = BASE_DIR / "data" / "processed"


def read_csv(filename):
    try:
        df = pd.read_csv(DATA_DIR / filename)
        return df.to_dict(orient="records")
    except FileNotFoundError:
        return None


def get_revenue(request):
    data = read_csv("monthly_revenue.csv")
    if data is None:
        return JsonResponse({"error": "File not found"}, status=404)
    return JsonResponse(data, safe=False)


def get_top_customers(request):
    data = read_csv("top_customers.csv")
    if data is None:
        return JsonResponse({"error": "File not found"}, status=404)
    return JsonResponse(data, safe=False)


def get_categories(request):
    data = read_csv("category_performance.csv")
    if data is None:
        return JsonResponse({"error": "File not found"}, status=404)
    return JsonResponse(data, safe=False)


def get_regions(request):
    data = read_csv("regional_analysis.csv")
    if data is None:
        return JsonResponse({"error": "File not found"}, status=404)
    return JsonResponse(data, safe=False)


def health(request):
    return JsonResponse({"status": "ok"})
