from concurrent.futures import ThreadPoolExecutor
import requests
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


class StudentConsolidatedProfileView(APIView):
    def get(self, request, student_id):
        base_url = "http://127.0.0.1:8000/api"

        # 1. Request-Response Pattern: Fetch vital student details first
        try:
            student_res = requests.get(
                f"{base_url}/students/{student_id}/", timeout=5
            )
            if student_res.status_code != 200:
                return Response(
                    {"error": "Student profile not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            student_data = student_res.json()
        except requests.RequestException:
            return Response(
                {"error": "Student service is currently unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # 2. Message Routing Pattern: Fetch Library & Payments in PARALLEL
        library_url = f"{base_url}/library/{student_id}/"
        payment_url = f"{base_url}/payments/?student_id={student_id}"

        # Use a thread pool to execute the external GET requests concurrently
        with ThreadPoolExecutor(max_workers=2) as executor:
            future_library = executor.submit(
                lambda: requests.get(library_url, timeout=5)
            )
            future_payment = executor.submit(
                lambda: requests.get(payment_url, timeout=5)
            )

            # Safely resolve library data with defaults on failure
            try:
                lib_res = future_library.result()
                library_data = (
                    lib_res.json()
                    if lib_res.status_code == 200
                    else {"has_fines": False, "amount_due": 0.00}
                )
            except requests.RequestException:
                library_data = {"has_fines": False, "amount_due": 0.00}

            # Safely resolve payment data with defaults on failure
            try:
                pay_res = future_payment.result()
                payment_data = pay_res.json() if pay_res.status_code == 200 else []
            except requests.RequestException:
                payment_data = []

        # Data processing: Calculate total tuition paid from history tokens
        total_paid = sum(
            float(payment.get("amount_paid", 0)) for payment in payment_data
        )

        # 3. Data Transformation Pattern: Map datasets to standard contract
        transformed_profile = {
            "integration_timestamp": timezone.now().isoformat(),
            "student_details": {
                "id": student_data.get("student_id"),
                "full_name": str(student_data.get("name", "")).upper(),
                "course_program": student_data.get("course"),
                "contact_email": student_data.get("email"),
            },
            "financial_clearance": {
                "has_library_penalties": library_data.get("has_fines"),
                "outstanding_library_balance": float(
                    library_data.get("amount_due", 0.00)
                ),
                "total_tuition_settled": total_paid,
                "is_cleared_to_register": not library_data.get("has_fines"),
            },
        }

        return Response(transformed_profile, status=status.HTTP_200_OK)