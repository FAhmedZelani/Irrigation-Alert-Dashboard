# mlpredictor/views.py
from django.shortcuts import render
from django.http import JsonResponse
from .ml_model import predict_irrigation


def home(request):
    return render(request, "mlpredictor/index.html")


# Optional: HTTP API (not used by the consumer now, but handy for testing)
# mlpredictor/views.py
def predict_api(request):
    try:
        soil = float(request.GET.get("soil", 0))
        water = float(request.GET.get("water", 0))
        pred = predict_irrigation(soil, water)
        if pred is None:
            return JsonResponse({"ok": False, "message": "Model not loaded"})

        # Map prediction to meaning
        if int(pred) == 1:
            message = "Irrigation is needed."
        else:
            message = "No irrigation required."

        return JsonResponse(
            {
                "ok": True,
                "irrigation_needed": bool(int(pred)),  # True/False
                "message": message,
            }
        )

    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)
